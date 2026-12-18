# ModelConda

ModelConda packages AI models as conda packages. A model package ships a small pointer to its
weights, and the conda solver installs it together with an inference engine and runtime that fit
the model and the machine. The weights download on first use and are checked against the sizes and
SHA-256 digests in the pointer.

It works with every installer for conda packages: conda, pixi, mamba, micromamba, and rattler.
Install from the `modelconda` channel together with conda-forge, for example
`conda install -c modelconda -c conda-forge doc-summarizer`.

| Repository | What it holds |
| --- | --- |
| [conda-model](https://github.com/modelconda/conda-model) | The `conda model` plugin |
| [conda-model-core](https://github.com/modelconda/conda-model-core) | `conda-model-core` with the `cm` command, and the pointer and engine descriptor schemas |
| [recipes](https://github.com/modelconda/recipes) | Recipes for every engine, model, and application in the channels |
| [conda-model-airllm](https://github.com/modelconda/conda-model-airllm), [conda-model-diffusers](https://github.com/modelconda/conda-model-diffusers) | Engine adapters for AirLLM and Diffusers |
| [examples](https://github.com/modelconda/examples) | Applications that depend on models |
| [modelconda.github.io](https://github.com/modelconda/modelconda.github.io) | The website at [modelconda.github.io](https://modelconda.github.io/) |
