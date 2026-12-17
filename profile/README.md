# ModelConda

ModelConda packages AI models as conda packages. A model package ships a small pointer to its
weights, and the conda solver installs it together with an inference engine and runtime that fit
the model and the machine. The weights download on first use and are checked against the sizes and
SHA-256 digests in the pointer.

It works with every conda-package installer: conda, pixi, mamba, micromamba, and rattler.

| Repository | What it holds |
| --- | --- |
| [conda-model](https://github.com/modelconda/conda-model) | `conda-model-core` and the `cm` command, the `conda model` plugin, and the pointer and engine schemas |
| [recipes](https://github.com/modelconda/recipes) | Recipes for every engine, model, and application in the channels |
| [conda-model-airllm](https://github.com/modelconda/conda-model-airllm), [conda-model-diffusers](https://github.com/modelconda/conda-model-diffusers) | Engine adapters for AirLLM and Diffusers |
| [examples](https://github.com/modelconda/examples) | Applications that depend on models |
| [modelconda.github.io](https://github.com/modelconda/modelconda.github.io) | The website at [modelconda.org](https://modelconda.org/) |
