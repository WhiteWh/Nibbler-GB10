# Nibbler for the large models on one DGX Spark

A fork of [Nibbler](https://github.com/HelgeMagnusKeck/Nibbler) and
[Nibbler for Mistral 5 Nano](https://github.com/HelgeMagnusKeck/Nibbler-Mistral-5-Nano) by Helge Keck, for two larger
models that the originals do not run. The originals keep one repository per model and cannot test these two, so we keep
them here: **one branch per model**.

| Branch | Model | Follows |
|---|---|---|
| [`qwen3.8-flash-next`](../../tree/qwen3.8-flash-next) | Qwen3.8-Flash-Next (NVFP4) | Nibbler, now at 0.4.12 |
| [`mistral-5-flash`](../../tree/mistral-5-flash) | Mistral 5 Flash 422B-A24B (NemoChonk-Flash, hVQ experts) | Nibbler for Mistral 5 Nano, now at 0.4.14 |

`main` holds only this page and the update script. Each branch is a complete source tree with the history of the
project it follows. The two projects have separate histories, so the branches are never merged into each other.

For Qwen4-35B-A3B or Mistral 5 Nano, use the originals.

## Machine

Built and measured on a GB10 machine (DGX Spark design), 128 GB, Linux. Each model needs nearly all of its memory, so
only one runs at a time. Windows is not tested.

## Qwen3.8-Flash-Next

```bash
git clone -b qwen3.8-flash-next https://github.com/WhiteWh/Nibbler-GB10.git nibbler-qwen
cd nibbler-qwen
NIBBLER_CMAKE_ARGS=-DNIBBLER_MODEL_FLASH_NEXT=ON bash build.sh fn all     # binaries in build/fn/bin
```

- Writing, one request, greedy: 57 (a short story) to 130 (a Python function) tokens/s
- Three requests at once, 504K tokens of context each: 126 tokens/s together
- Context: 3 slots of 512K; pictures and video

Options, accuracy, model files and limits: [docs/flash-next.md](../../blob/qwen3.8-flash-next/docs/flash-next.md)

## Mistral 5 Flash 422B-A24B

```bash
git clone -b mistral-5-flash https://github.com/WhiteWh/Nibbler-GB10.git nibbler-mistral
cd nibbler-mistral
cmake -S . -B build/flash -G Ninja -DCMAKE_BUILD_TYPE=Release -DFP4_COMPONENTS=all -DNIBBLER_FLASH=ON
cmake --build build/flash
```

- Writing, one request, answers in coding sessions, temperature 0.6: 45 tokens/s
- Three requests at once: 91 tokens/s together
- Reading: about 1,600 tokens/s
- Context: 3 slots of 460,800 tokens

The writing speeds use a draft head that we trained further; it is not published. With the release's own head writing
is slower. All of them use `--vq-r13`: the experts without their residuals, which the memory requires.

Options, model files and limits: [docs/flash/README.md](../../blob/mistral-5-flash/docs/flash/README.md)

## Updates from the originals

`bash sync.sh` fetches both originals and shows how far each branch is behind and which files would conflict. It changes
no branch. A new version is merged here only after the tests have passed on the machine with the model itself, so a branch
can be some versions behind.

Changes that also help the original models go to the originals as pull requests.

## License

MIT, as the originals ([LICENSE](LICENSE)). The models have licenses of their own.
