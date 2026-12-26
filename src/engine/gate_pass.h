// gate_pass.h - the quality gate's score pass (tests/gate/gate_run.cpp) on a core that is already open, so a start that
// takes long (weights on a slow disk) serves more than one check: tests/gate/w4_calib after its dump (the reference),
// and the server before its first request (NIBBLER_GATE_REF, NIBBLER_GATE_OUT; off by default; engine.cpp).
// The documents and the ids to gather are those of <ref dir>/<set>.bin; writes <out dir>/<set>.bin for tools/gate/compare.py.
#pragma once

#include <cstdint>
#include <cstdio>
#include <cstring>
#include <filesystem>
#include <format>
#include <fstream>
#include <iterator>
#include <string>
#include <string_view>
#include <vector>

#include "src/engine/core.h"

namespace fp4::engine {

inline bool gate_pass(Core& core, const std::filesystem::path& ref_dir, const std::filesystem::path& out_dir, int max_tokens,
                      std::string* err) {
    constexpr size_t K = kScoreTop;
    std::error_code ec;
    std::filesystem::create_directories(out_dir, ec);
    for (const char* set : {"chat", "score", "copy", "agent"}) {
        std::ifstream f(ref_dir / (std::string(set) + ".bin"), std::ios::binary);
        const std::string in((std::istreambuf_iterator<char>(f)), std::istreambuf_iterator<char>());
        size_t pos = 8;
        bool ok = in.size() >= 24 && in.compare(0, 8, "NBGATE01") == 0;
        auto get = [&](void* p, size_t n) {
            if (!ok || n > in.size() - pos) return void(ok = false);
            std::memcpy(p, in.data() + pos, n), pos += n;
        };
        auto u32 = [&] { uint32_t v = 0; get(&v, 4); return v; };
        struct Doc { std::string name; std::vector<int32_t> tokens, ids; ScoreRows r; };
        const uint32_t k = u32(), nd = u32(), flags = u32(), meta_n = u32();
        ok = ok && k == K && nd < 100000 && meta_n <= in.size() - pos;
        if (ok) pos += meta_n;
        std::vector<Doc> docs(ok ? nd : 0);
        for (Doc& d : docs) {
            const uint32_t nl = u32();
            if (!ok || nl > in.size()) { ok = false; break; }
            d.name.resize(nl), get(d.name.data(), nl);
            const uint32_t n = u32();
            if (!ok || n > in.size() / 4) { ok = false; break; }
            d.tokens.resize(n), get(d.tokens.data(), n * 4ull);
        }
        for (Doc& d : docs) {
            const size_t n = d.tokens.size();
            if (!ok) break;
            d.ids.resize(n * K), get(d.ids.data(), n * K * 4);
            pos += n * K * 4 + n * 8 + (flags & 1 ? n * K * 4 + n * 4 : 0);
        }
        if (!ok) {
            *err = std::format("{} is not a gate file", (ref_dir / set).string());
            return false;
        }
        std::erase_if(docs, [&](const Doc& d) { return static_cast<int>(d.tokens.size()) > max_tokens; });
        size_t positions = 0;
        for (Doc& d : docs) {
            if (!core.reset(0, err) || !core.score(0, d.tokens, d.ids, &d.r, err)) return false;
            positions += d.tokens.size();
        }
        std::string o = "NBGATE01";
        auto put = [&](const auto& v) { o.append(reinterpret_cast<const char*>(v.data()), v.size() * sizeof(v[0])); };
        auto put32 = [&](size_t v) { const uint32_t x = static_cast<uint32_t>(v); o.append(reinterpret_cast<const char*>(&x), 4); };
        const std::string meta = std::format("{{\"form\": \"{}\", \"set\": \"{}\", \"positions\": {}}}", stage_name(core.stage2()), set, positions);
        put32(K), put32(docs.size()), put32(1), put32(meta.size()), o += meta;
        for (const Doc& d : docs) put32(d.name.size()), o += d.name, put32(d.tokens.size()), put(d.tokens);
        for (const Doc& d : docs)
            put(d.r.top_id), put(d.r.top_lp), put(d.r.rest), put(d.r.next_lp), put(d.r.gather_lp), put(d.r.gather_rest);
        std::ofstream w(out_dir / (std::string(set) + ".bin"), std::ios::binary);
        if (!w.write(o.data(), static_cast<std::streamsize>(o.size()))) {
            *err = "cannot write the gate file";
            return false;
        }
        std::fprintf(stderr, "gate pass: %s, %zu documents, %zu positions\n", set, docs.size(), positions);
    }
    return core.reset(0, err);
}

}  // namespace fp4::engine
