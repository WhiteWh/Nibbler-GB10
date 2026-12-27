<p align="center"><img src="docs/readme/banner.svg" width="100%" alt="Nibbler-GB10: large language models, each on one NVIDIA DGX Spark. Qwen4-35B-A3B 198-228 tok/s, Qwen3.8-Flash-Next 57-130 tok/s, Mistral 5 Nano 95B 84-95 tok/s, Mistral 5 Flash 422B 45 tok/s"></p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-257de0"></a>
  <img alt="Machine: DGX Spark, GB10, 128 GB" src="https://img.shields.io/badge/machine-DGX%20Spark%20%C2%B7%20GB10%20%C2%B7%20128%20GB-76b900?logo=nvidia&logoColor=white">
  <img alt="CUDA 13.0" src="https://img.shields.io/badge/CUDA-13.0-76b900">
  <img alt="C++23" src="https://img.shields.io/badge/C%2B%2B-23-00599c?logo=cplusplus&logoColor=white">
  <img alt="APIs: OpenAI and Anthropic" src="https://img.shields.io/badge/API-OpenAI%20%C2%B7%20Anthropic-f47230">
</p>

<p align="center">
  <a href="#models">Models</a> · <a href="#speed">Speed</a> · <a href="#accuracy">Accuracy</a> · <a href="#start">Start</a> ·
  <a href="#files-to-download">Files</a> · <a href="#how-it-was-measured">Sources</a> · <a href="#the-originals">The originals</a>
</p>

A fork of Helge Keck's [Nibbler](https://github.com/HelgeMagnusKeck/Nibbler) that brings five models to one machine: the
two that Nibbler was written for, and three larger ones that it does not take. Nibbler is an inference engine in C++ and
CUDA, written kernel by kernel for NVIDIA's Blackwell chip with unified memory. It serves the APIs that coding agents
use, and everything runs on your own machine.

## Models

**One branch per model.** Each branch is a complete source tree. Agent-Venus shares the branch of the model it was made from.

| Model | Weights on Hugging Face | Branch | Engine version |
|---|---|---|---|
| **Qwen4-35B-A3B** | [nvidia/Qwen4-35B-A3B-NVFP4](https://huggingface.co/nvidia/Qwen4-35B-A3B-NVFP4) | [`qwen4-35b`](../../tree/qwen4-35b) | Nibbler 0.4.16, with a switch that records training data for the draft head (off by default) |
| **Qwen3.8-Flash-Next** | [nvidia/Qwen3.8-Flash-Next-NVFP4](https://huggingface.co/nvidia/Qwen3.8-Flash-Next-NVFP4) | [`qwen3.8-flash-next`](../../tree/qwen3.8-flash-next) | ours, on Nibbler 0.4.16 |
| **Agent-Venus-125BA6B**, a fine-tune of Qwen3.8-Flash-Next | [wzy2786/Agent-Venus-125BA6B-NVFP4](https://huggingface.co/wzy2786/Agent-Venus-125BA6B-NVFP4) | [`qwen3.8-flash-next`](../../tree/qwen3.8-flash-next), the same build | the same |
| **Mistral 5 Nano 95B-A7B** | [mistralai/NemoChonk-Nano-95B-A7B-Preview](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) | [`mistral-5-nano`](../../tree/mistral-5-nano) | Nibbler for Mistral 0.4.17, with our workaround for a driver error |
| **Mistral 5 Flash 422B-A24B** | [mistralai/NemoChonk-Flash-422B-A24B-Preview](https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview) | [`mistral-5-flash`](../../tree/mistral-5-flash) | ours, on Nibbler for Mistral 0.4.17 |

**Which one?**

- **Qwen4-35B** is the fastest, and serves up to 8 requests at once by default with up to 1M tokens of context.
- **Qwen3.8-Flash-Next** is a larger model with three slots of 512K tokens, pictures and video.
- **Agent-Venus** is that model tuned further for agents by inclusionAI. It writes more slowly than the original, and [some of its long answers repeat themselves](#agent-venus).
- **Mistral 5 Nano** reads pictures and leaves about 35 GiB of memory free with six slots of 512K tokens.
- **Mistral 5 Flash** is the largest. It takes nearly all of the machine's memory.

Only one of Qwen3.8-Flash-Next, Agent-Venus and Mistral 5 Flash fits at a time.

## Speed

All numbers are from machines with NVIDIA's GB10 and 128 GB. **Every model was measured with its own test, so the charts
show what to expect from each model and are not a race between them.** [Where each number is from](#how-it-was-measured)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/writing-dark.svg">
  <img src="docs/readme/writing-light.svg" width="100%" alt="Writing, one request, tokens per second: Qwen4-35B-A3B 198-228, Qwen3.8-Flash-Next 57-130, Mistral 5 Nano 84-95, Mistral 5 Flash 45">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/parallel-dark.svg">
  <img src="docs/readme/parallel-light.svg" width="100%" alt="Several requests at once, tokens per second together: Qwen4-35B-A3B 525 with 8, Mistral 5 Nano 251 with 6, Qwen3.8-Flash-Next 126 with 3, Mistral 5 Flash 91 with 3">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/reading-dark.svg">
  <img src="docs/readme/reading-light.svg" width="100%" alt="Reading the prompt, tokens per second: Qwen4-35B-A3B 6,332 at 128K tokens, Qwen3.8-Flash-Next about 2,000 at about 500K, Mistral 5 Nano 5,500 at 32K, Mistral 5 Flash 1,665 at 48K">
</picture>

### The numbers

Tokens per second.

| | Qwen4-35B | Qwen3.8-Flash-Next | Mistral 5 Nano | Mistral 5 Flash |
|---|---:|---:|---:|---:|
| Writing, one request | 198-228 | 57-130 | 84-95 | 45 |
| 2 at once, together | 389 | 90 | | |
| 3 at once, together | | 126 | 170 | 91 |
| 4 at once, together | 445 | | 230 | |
| 6 at once, together | | | 251 | |
| 8 at once, together | 525 | | | |
| Reading, short prompt | 5,789 (4K) | | 5,250 (4K) | 1,576 (6K) |
| Reading, long prompt | 6,332 (128K) | about 2,000 (500K) | 5,500 (32K) | 1,665 (48K) |
| Slots x context, tested | 8, up to 1M | 3 x 512K | 6 x 512K | 3 x 460,800 |

<details>
<summary><b>Qwen4-35B-A3B in detail</b></summary>

Server 0.4.8 with its defaults, three languages each:

| Test (C++ / C# / JavaScript) | tokens/s |
|---|---:|
| Write new code | 198 / 228 / 215 |
| Rewrite a whole file | 754 / 440 / 494 |
| Edit a file as an agent does | 499 / 457 / 481 |
| Write tests | 202 / 260 / 260 |
| Think, then code | 163 / 155 / 148 |
| **Mean of these 15 tests** | **330** |
| Prose, mean of 6 tests | 152 |

| Prompt | 4K | 32K | 128K | 256K | 512K | 1M |
|---|---:|---:|---:|---:|---:|---:|
| Reading, tokens/s | 5,789 | 6,473 | 6,332 | 6,066 | 5,644 | 4,946 |

Rewriting and editing are fast because the answer mostly copies the prompt.

</details>

<details>
<summary><b>Qwen3.8-Flash-Next in detail, against a llama.cpp-based server</b></summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/qwen38-dark.svg">
  <img src="docs/readme/qwen38-light.svg" width="100%" alt="Qwen3.8-Flash-Next, tokens per second, Nibbler against a llama.cpp-based server with a Q5 GGUF: a Python function 130 against 43-56, 17 x 23 103 against 45, why the sky is blue 82 against 45, the causes of World War I 72 against 41-43, a short story 57 against 34-39">
</picture>

The two servers use different 4 and 5-bit forms of the same model, and Nibbler drafts with DFlash 2.

With a conversation of 504K tokens in each slot:

| Requests writing at once | Each | Together |
|---|---:|---:|
| 1 | 80 | 80 |
| 2 | 46-49 | 90 |
| 3 | 42-46 | 126 |

Three documents of 504K tokens were searched at once: 3 of 3 found, and the second turn came from the cache in 0.2 s.

The numbers above are from the build on Nibbler 0.4.12. The one on 0.4.16, against it on 53 prompts at temperature 0:
Russian text +7.5 % (5.6 to 9.5), code +2.9 % (-0.4 to +6.6), English -0.7 % (-5.4 to +3.5).

</details>

<a id="agent-venus"></a>
<details>
<summary><b>Agent-Venus-125BA6B in detail, against Qwen3.8-Flash-Next</b></summary>

The same server and settings for both (3 slots x 512K, `dense_w4` side files), one request at a time, 500 tokens, greedy,
thinking off, the same 16 prompts, on our build of Nibbler 0.4.12. Tokens per second:

| Text | Agent-Venus | Qwen3.8-Flash-Next |
|---|---:|---:|
| Russian | 37.3 | 44.6 |
| Code | 79.1 | 95.5 |
| English | 43.8 | 56.5 |

Both use the draft head made for Qwen3.8-Flash-Next. It guesses fewer tokens a round for Agent-Venus: 1.59 against 1.81
on Russian, 4.80 against 4.94 on code, 2.24 against 2.56 on English.

**Repeated text.** In one three-hour agent session, 18 of 243 answers of Agent-Venus got stuck repeating themselves,
after about 230K tokens of context. In other tasks it was rarer, but it happened from 68K tokens on. It also happened
without our side file. Qwen3.8-Flash-Next had none in the same task.

</details>

<details>
<summary><b>Mistral 5 Nano 95B-A7B in detail</b></summary>

| Test | Version | tokens/s |
|---|---|---:|
| Writing 384 tokens, median of three prompts, three rounds | 0.4.13 | 92.8-94.6 |
| Writing 1,024 tokens, the same, two rounds | 0.4.13 | 83.9 / 85.8 |
| An agent rewrites a file of 200 lines | 0.4.14 | 360 |
| An agent changes one function | 0.4.14 | 240 |
| 3 requests at once, together | 0.4.13 | 168-172 |
| 4 requests at once, together | 0.4.14 | 230 / 231 |
| 6 requests at once, together | 0.4.13 | 249-253 |
| Reading 4K tokens | 0.4.13 | 5,239-5,267 |
| Reading 32K tokens | 0.4.14 | 5,494 / 5,503 |

- With `--copy-wide 128` and `--snapshots 5`, rewriting a whole file rose by another 25 to 53 % in the same report.
- 30 of 30 questions about pictures were answered right. Exact transcription of long texts from pictures was not: 0 of 9.
- About 2,500 requests of live traffic in 21 hours on 0.4.13, with no logged error.

</details>

<details>
<summary><b>Mistral 5 Flash 422B-A24B in detail</b></summary>

| Test | |
|---|---:|
| 31 answers inside coding sessions, 12,225 tokens, temperature 0.6, mean of the answers, two runs | 44.4 / 44.6 tokens/s |
| Three requests at once | 91 tokens/s together |
| Reading 6,329 tokens | 1,576 tokens/s |
| Reading 47,516 tokens | 1,665 tokens/s |

- `--vq-r13`: the experts without their residuals, which the memory requires.
- The writing speeds use [a draft head that we trained further](https://huggingface.co/Whitles/Mistral-5-Flash-422B-Nibbler-draft-head). A draft head proposes tokens and the model checks each
  one, so the texts stay the same: 31 of 31 here. On these answers, which the training had not seen, it accepts 2.4 %
  more tokens a round than the release's head (95 %: 1.3 to 3.4) and writes 1.8 % faster (0.8 to 2.8). Without
  it the engine uses the release's head.

</details>

## Accuracy

Speed that costs precision is measured against the model without the shortcut.

| Model | Compared | Result |
|---|---|---|
| Qwen4-35B | the server against Qwen's BF16 model, prose / code | mean KL divergence 0.0637 / 0.0275 (server 0.4.2) |
| Qwen3.8-Flash-Next | the serving set with its side file against the checkpoint without shortcuts | mean KL divergence 0.062, gate passed |
| Mistral 5 Nano | the server against the BF16 reference | KL divergence 0.0098, the same top token 96.5 % |
| Mistral 5 Flash | | **not measured yet** against the release |

The references and texts differ, so the rows cannot be compared with each other.

## Start

You need a DGX Spark or another GB10 machine with 128 GB, DGX OS 7 (driver 580 or newer), CUDA 13.0, g++-14, CMake and
Ninja. Put the model files on a fast SSD.

### Qwen4-35B-A3B

The [release packages](https://github.com/HelgeMagnusKeck/Nibbler/releases) of the original are the easy way:
`./install.sh` also downloads the model. From source:

```bash
git clone --single-branch -b qwen4-35b https://github.com/WhiteWh/Nibbler-GB10.git nibbler-qwen4
cd nibbler-qwen4 && bash build.sh main all          # the server is build/main/bin/nibbler
```

Installation and settings: [docs/linux.md](../../blob/qwen4-35b/docs/linux.md)

### Qwen3.8-Flash-Next

```bash
git clone --single-branch -b qwen3.8-flash-next https://github.com/WhiteWh/Nibbler-GB10.git nibbler-qwen38
cd nibbler-qwen38 && NIBBLER_CMAKE_ARGS=-DNIBBLER_MODEL_FLASH_NEXT=ON bash build.sh fn all

build/fn/bin/nibbler --model-dir <Qwen3.8-Flash-Next-NVFP4> --drafter-dir <Qwen3.8-Flash-Next-DFlash2> \
    --w4-file <flash-next-w4>/dense-nvfp4.safetensors --slots 3 --ctx 524288 --kv-gib 21 --snapshots 8 --image-cache-mib 128 --port 8085
```

The side file for `--w4-file` is made with `tools/w4cal`. How, and what happens without it:
[docs/flash-next.md](../../blob/qwen3.8-flash-next/docs/flash-next.md)

### Agent-Venus-125BA6B

The build of Qwen3.8-Flash-Next above, with the folder of Agent-Venus and the same drafter:

```bash
build/fn/bin/nibbler --model-dir <Agent-Venus-125BA6B-NVFP4> --drafter-dir <Qwen3.8-Flash-Next-DFlash2> \
    --slots 3 --ctx 524288 --kv-gib 21 --snapshots 8 --image-cache-mib 128 --port 8085
```

The side file of Qwen3.8-Flash-Next does not fit it. One made for Agent-Venus with `tools/w4cal` makes writing faster:
[docs/flash-next.md, fine-tunes](../../blob/qwen3.8-flash-next/docs/flash-next.md#fine-tunes-of-the-same-model)

### Mistral 5 Nano 95B-A7B

The [release packages](https://github.com/HelgeMagnusKeck/Nibbler-Mistral-5-Nano/releases) of the original are the easy
way. From source, with the options of the measured server:

```bash
git clone --single-branch -b mistral-5-nano https://github.com/WhiteWh/Nibbler-GB10.git nibbler-nano
cd nibbler-nano && bash build.sh nano all

build/nano/bin/nibbler --models <NemoChonk-Nano-95B-A7B-Preview> --slots 6 --ctx 524288 --trunk8 --head8 --head-screen \
    --prompt-a8 2 --prompt-moe4 --kv8 --moe-sparse --mtp 2 --mtp-hot 32768 --copy 32 \
    --copy-wide 128 --snapshots 5 --prompt-budget 1024 --port 8085
```

### Mistral 5 Flash 422B-A24B

```bash
git clone --single-branch -b mistral-5-flash https://github.com/WhiteWh/Nibbler-GB10.git nibbler-flash
cd nibbler-flash && NIBBLER_CMAKE_ARGS=-DNIBBLER_FLASH=ON bash build.sh flash all

build/flash/bin/nibbler --models <trunk> --vq <NemoChonk-Flash-422B-A24B-Preview-VQ-GGUF> --vq-r13 \
    --trunk8 --head8 --trunk4 gdp,dsa,dense,shared,mtp --kv8 --mtp 5 --mtp-hot 32768 --head-screen \
    --prompt-moe8 --prompt-t4x2 --prompt-chunk 4096 --copy 16 --slots 3 --ctx 460800 --keep-free-gib 3 --port 8085
```

`<trunk>` is the release without its experts. This fetches only that part, 37 of 258 GB:

```bash
python3 tools/fetch-flash-trunk.py --out <trunk>    # from this branch, main
```

Optional, about 2 % faster writing: put `NIBBLER_NANO_MTP_WEIGHTS=<mtp-head.bin>` before the command, with our
[draft head](https://huggingface.co/Whitles/Mistral-5-Flash-422B-Nibbler-draft-head).

Options and limits: [docs/flash/README.md](../../blob/mistral-5-flash/docs/flash/README.md)

### Ask it something

```bash
curl http://127.0.0.1:8085/v1/chat/completions -H 'Content-Type: application/json' \
    -d '{"messages": [{"role": "user", "content": "Write a haiku about four bits."}]}'
```

The server also answers the OpenAI Responses and Anthropic Messages APIs, and shows a dashboard at
`http://127.0.0.1:8085/`.

## Files to download

| Model | What | Where | Size | License |
|---|---|---|---:|---|
| Qwen4-35B | model | [nvidia/Qwen4-35B-A3B-NVFP4](https://huggingface.co/nvidia/Qwen4-35B-A3B-NVFP4) | 44 GB | Apache 2.0 |
| | drafter | [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) | 0.8 GB | Apache 2.0 |
| | 4-bit side file | [HelgeKeck/Qwen4-35B-A3B-NVFP4-Nibbler](https://huggingface.co/HelgeKeck/Qwen4-35B-A3B-NVFP4-Nibbler) | 0.8 GB | Apache 2.0 |
| Qwen3.8-Flash-Next | model | [nvidia/Qwen3.8-Flash-Next-NVFP4](https://huggingface.co/nvidia/Qwen3.8-Flash-Next-NVFP4) | 133 GB | NVIDIA Open Model License |
| | drafter | [incoai/Qwen3.8-Flash-Next-DFlash2](https://huggingface.co/incoai/Qwen3.8-Flash-Next-DFlash2) | 1.2 GB | Apache 2.0 |
| Agent-Venus | model, made from [inclusionAI/Agent-Venus-125BA6B](https://huggingface.co/inclusionAI/Agent-Venus-125BA6B) | [wzy2786/Agent-Venus-125BA6B-NVFP4](https://huggingface.co/wzy2786/Agent-Venus-125BA6B-NVFP4) | 133 GB | Qwen Community License 1.0 |
| | drafter | that of Qwen3.8-Flash-Next | | |
| Mistral 5 Nano | model | [mistralai/NemoChonk-Nano-95B-A7B-Preview](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) | 63 GB | Mistral 5 Ecosystem Open-Weight License |
| | 4-bit trunk, optional | [HelgeKeck/Mistral-5-Nano-95B-A7B-Nibbler](https://huggingface.co/HelgeKeck/Mistral-5-Nano-95B-A7B-Nibbler) | 1.9 GB | the same |
| Mistral 5 Flash | trunk | [mistralai/NemoChonk-Flash-422B-A24B-Preview](https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview), with [`tools/fetch-flash-trunk.py`](tools/fetch-flash-trunk.py) | 37 GB | Mistral 5 Ecosystem Open-Weight License |
| | experts | [Baekpica/NemoChonk-Flash-422B-A24B-Preview-VQ-GGUF](https://huggingface.co/Baekpica/NemoChonk-Flash-422B-A24B-Preview-VQ-GGUF), the `*-experts.gguf` files | 102 GB | the same |
| | draft head, optional | [Whitles/Mistral-5-Flash-422B-Nibbler-draft-head](https://huggingface.co/Whitles/Mistral-5-Flash-422B-Nibbler-draft-head) | 0.5 GB | the same |

## How it was measured

| Model | Machine and server | Source |
|---|---|---|
| Qwen4-35B | ASUS Ascent GX10, Nibbler 0.4.8, defaults, 1M context, 8 slots, one run of each test | our measurement, in [Nibbler's README](https://github.com/HelgeMagnusKeck/Nibbler#speed) |
| Qwen3.8-Flash-Next | GB10, this branch on Nibbler 0.4.11/0.4.12; short tests greedy with thinking off, the second of two runs | [docs/flash-next.md](../../blob/qwen3.8-flash-next/docs/flash-next.md) |
| Agent-Venus | GB10, our build on Nibbler 0.4.12, 16 prompts, greedy with thinking off, one run | our measurement |
| Mistral 5 Nano | MSI EdgeXpert, 0.4.13 and 0.4.14 in Docker, a machine in daily use | another user's [test report](https://github.com/HelgeMagnusKeck/Nibbler-Mistral-5-Nano/issues/8) |
| Mistral 5 Flash | GB10, this branch: writing on 0.4.15; reading and three at once on 0.4.14 (`b44b3b1`) | our measurement; the older ones in [our pull request](https://github.com/HelgeMagnusKeck/Nibbler-Mistral-5-Nano/pull/19) |

- The numbers of Qwen4-35B and Mistral 5 Nano are from older versions than their branches (0.4.16 and 0.4.17). For Qwen4-35B, 0.4.16 is only built on our machine, not run with the model.
- The driver error: on driver 580.196.07, `cudaGraphExecUpdate` reports success but keeps the old cluster size, so a short prompt read after a shorter one can come out wrong. On Mistral 5 Nano with prompt graphs on, 0.4.17 gave the right text on 9 of 46 short requests, and with our workaround on all 46. Prompt graphs are off by default on Linux since 0.4.17. `nano_graph_update_test` in the two Mistral branches shows the error on a machine without a model.
- The accuracy of Qwen4-35B and Mistral 5 Nano was measured by the original's author on an RTX Spark laptop.
- The charts are drawn by [`docs/readme/charts.py`](docs/readme/charts.py).

## The originals

| Branches | Follow |
|---|---|
| `qwen4-35b`, `qwen3.8-flash-next` | [HelgeMagnusKeck/Nibbler](https://github.com/HelgeMagnusKeck/Nibbler) |
| `mistral-5-nano`, `mistral-5-flash` | [HelgeMagnusKeck/Nibbler-Mistral-5-Nano](https://github.com/HelgeMagnusKeck/Nibbler-Mistral-5-Nano) |

The originals keep one repository per model and cannot test the larger models, so those live here. `main` holds only
this page and its tools. `bash sync.sh` shows how far each branch is behind its original and which files would
conflict; it changes nothing. For the larger models, a new version is merged only after its tests have passed with
the model itself.

Changes that also help the original models go to the originals as pull requests. On Windows and RTX Spark laptops, use
the originals: this fork is built and tested on Linux only.

## License and thanks

The code is under the [MIT License](LICENSE), as the originals. The models keep their own licenses.

Thanks to Helge Keck for Nibbler, to Baekpica for the vector-quantized experts of Mistral 5 Flash, to incoai and RadixArk for the
DFlash 2 drafters, and to the author of the Mistral 5 Nano test report.
