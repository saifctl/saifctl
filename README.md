<img src="art/banner.svg" width="100%" alt="Terminal: Saif Gaida, Tunis, Tunisia. Focus on LLM inference, AI infrastructure and eBPF. Works in cloud infrastructure and production support. Speaks English, French and Arabic.">

<img src="art/shooter.svg" width="100%" alt="A small ship shooting down my active days on the GitHub contribution graph">

## LLM inference and AI infrastructure

<img src="art/chip.webp" width="100%" alt="An AI accelerator: a mirrored die between stacks of memory, with glowing tokens running along the board">

I work on what happens between a prompt and its answer: parsing, batching, attention, operators, and the kernel underneath. This is where my patches sit.

<img src="art/stack.svg" width="100%" alt="My patches in the inference stack. Agents and tools: vLLM. Batching: mistral.rs. Attention and cache: llama.cpp. Model format: ONNX. On-device kernels: ExecuTorch. Linux kernel: Tetragon and shirudo.">

| Project | What the patch does | Status |
|:---|:---|:---:|
| [**`vllm-project/vllm`**](https://github.com/vllm-project/vllm/pull/76679) | Parses streaming tool calls without rereading the whole buffer on every token | ![Status](https://img.shields.io/github/pulls/detail/state/vllm-project/vllm/76679?label=patch&style=flat-square&logo=github) |
| [**`ggml-org/llama.cpp`**](https://github.com/ggml-org/llama.cpp/pull/35106) | Splits CPU flash attention across quantized caches and several sequences | ![Status](https://img.shields.io/github/pulls/detail/state/ggml-org/llama.cpp/35106?label=patch&style=flat-square&logo=github) |
| [**`EricLBuehler/mistral.rs`**](https://github.com/EricLBuehler/mistral.rs/pull/2597) | Stops batched LFM2 models crashing or leaking context between requests | ![Status](https://img.shields.io/github/pulls/detail/state/EricLBuehler/mistral.rs/2597?label=patch&style=flat-square&logo=github) |
| [**`pytorch/executorch`**](https://github.com/pytorch/executorch/pull/27191) | Adds 3D adaptive average pooling to the portable kernels | ![Status](https://img.shields.io/github/pulls/detail/state/pytorch/executorch/27191?label=patch&style=flat-square&logo=github) |
| [**`onnx/onnx`**](https://github.com/onnx/onnx/pull/9068) | Breaks `DepthToSpace` down into basic operators in every released version | ![Status](https://img.shields.io/github/pulls/detail/state/onnx/onnx/9068?label=patch&style=flat-square&logo=github) |
| [**`cilium/tetragon`**](https://github.com/cilium/tetragon/pull/6304) | Names the kernel type that was found when a syscall hook is rejected | ![Status](https://img.shields.io/github/pulls/detail/state/cilium/tetragon/6304?label=patch&style=flat-square&logo=github) |
| [**`shirudo-dev/shirudo`**](https://github.com/shirudo-dev/shirudo/pull/596) | Extends dependency updates to the eBPF tools that were being missed | ![Status](https://img.shields.io/github/pulls/detail/state/shirudo-dev/shirudo/596?label=patch&style=flat-square&logo=github) |

<details>
<summary><b>vLLM: why streaming tool calls slowed down as they grew</b></summary>
<br>

While a model streams a tool call, the parser tried to read the whole buffer as JSON on every new token. A call twice as long cost about four times the work. Most fragments can't be complete JSON, and the last character is enough to tell, so the patch checks that first.

The benchmark from the issue went from 1.33 s to 0.65 s. About 600,000 generated fragments gave the same answers as the old code. [Read the patch](https://github.com/vllm-project/vllm/pull/76679).

</details>

<details>
<summary><b>mistral.rs: one crash that was hiding two wrong answers</b></summary>
<br>

LFM2 models crashed when several requests ran together. Behind the shape error were two quieter bugs: a memory layout that made the CPU read the wrong numbers for each request, and padding from short prompts leaking into their saved state. The patch fixes all three. [Read the patch](https://github.com/EricLBuehler/mistral.rs/pull/2597).

</details>

<details>
<summary><b>llama.cpp: sharing attention work across CPU cores</b></summary>
<br>

A faster path for long contexts splits the KV cache between threads, but it only ran for one sequence with an uncompressed cache. The patch opens it to quantized caches and to several sequences at once. All 6,410 flash attention tests pass on CPU. [Read the patch](https://github.com/ggml-org/llama.cpp/pull/35106).

</details>

## Bee run

<a href="https://saifctl.github.io/saifctl/play/"><img src="play/preview.webp" width="100%" alt="Gameplay: a pixel bee hops across flowers at dusk, collecting pollen and dodging wasps"></a>

**[Play it in your browser](https://saifctl.github.io/saifctl/play/)**. Hop from flower to flower, collect pollen, dodge the wasps. Space or tap to hop, and again in the air to flap.

## What I work with

<img src="art/hive.svg" width="100%" alt="Skills as a honeycomb: vLLM, llama.cpp, PyTorch, ONNX, Python, C++, Rust, eBPF, Linux, C, Go, Docker, Prometheus, Terraform, AWS, Azure, GitHub Actions, Jenkins, TypeScript, React">

## Play with these

| | |
|---|---|
| <a href="https://saifctl.github.io/ray-tracing-agent/web/"><img src="glass-spheres.png" width="360" alt="Three glass spheres on a dark table at sunset"></a> | **[Ray tracer](https://saifctl.github.io/ray-tracing-agent/web/)**<br>Drag glass, metal and light around in real time, then export the scene to your own site. Rust and WebGL.<br>[See the code](https://github.com/saifctl/ray-tracing-agent) |
| <a href="https://saifctl.github.io/drone-lab/"><img src="https://raw.githubusercontent.com/saifctl/drone-lab/main/docs/week-7.png" width="360" alt="Path planning lab with a route through two walls"></a> | **[Drone lab](https://saifctl.github.io/drone-lab/)**<br>Eight weeks of browser labs, from balancing thrust to training a policy, tied to the code of 16 real drone projects.<br>[See the code](https://github.com/saifctl/drone-lab) |
| <a href="https://github.com/saifctl/IAM"><img src="art/iam.svg" width="360" alt="A person passes three of four rights to an agent, which passes one to a sub-agent"></a> | **[IAM lab](https://github.com/saifctl/IAM)**<br>Contain a compromised contractor, rotate secrets live, and make AI agents prove what they are allowed to do. Conjur, Okta and Cedar.<br>[Start the lab](https://github.com/saifctl/IAM/blob/main/conjur-sandbox-lab/README.md) |

## What I keep coming back to

| Language model engines | Kernel security | Things that move |
|---|---|---|
| <img src="art/inference.webp" width="270" alt="Signals lit between five panes of glass, like layers in a network"> | <img src="art/security.webp" width="270" alt="A red block held at a gate of green light"> | <img src="art/motion.webp" width="270" alt="A drone crossing a lit race gate"> |
| Making inference faster and correct on ordinary hardware | eBPF, sandboxes, and deciding what a program may touch | Ray tracing, drones, and animation drawn with code |

## Roles that fit me

| Role | What I'd bring on day one |
|---|---|
| AI infrastructure or inference engineer | Patches in review at vLLM, llama.cpp, mistral.rs, ExecuTorch and ONNX, with the cloud and Linux skills to run them |
| AI engineer | Agents with signed, limited permissions, and the tooling around them |
| Application or production support engineer | Three years on finance platforms: logs, SQL, integrations, and owning the ticket to the end |
| Cloud, platform or DevOps engineer | Terraform on AWS and Azure, GitHub Actions and Jenkins, containers, Linux automation |
| Cloud native security engineer | eBPF sandboxing, secrets and identity labs, patches sent to Tetragon and shirudo |
| Murex MX.3 consultant | Platform configuration, data investigations and end-of-day batches |
| Full stack developer | TypeScript, React, Next.js and Python for freelance clients |

<p align="center">
<a href="https://www.linkedin.com/in/saif-gaida"><img src="https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge" alt="LinkedIn"></a>
<a href="https://saifctl.github.io/ray-tracing-agent/web/"><img src="https://img.shields.io/badge/Ray_tracer-b45309?style=for-the-badge" alt="Ray tracer"></a>
<a href="https://saifctl.github.io/drone-lab/"><img src="https://img.shields.io/badge/Drone_lab-15803d?style=for-the-badge" alt="Drone lab"></a>
</p>
