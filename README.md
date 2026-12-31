# share

**A repository for hosting several helper scripts usable from many other repositories.**

<div class="warning">

**Implementation Detail:** This repository is not intended to be used by anyone other than Sigseis. Using it may result in surprising difficulties as I change and develop the scripts in the future.

</div>

## Usage

The intended way to use this share is to make it a submodule in another project (named `share` at the root). Then, you can setup a `justfile` to proxy your commands into the share scripts.

**For example:**

```justfile
# ==============================================================================
# REQUIRES
# ==============================================================================

# ------------------------------------------------------------------------------
git := require("git")
uv := require("uv")

# ==============================================================================
# PRIVATE
# ==============================================================================

# ------------------------------------------------------------------------------
[default]
[private]
help *ARGS:
    @just proxy {{ ARGS }} --help

# ------------------------------------------------------------------------------
[private]
proxy *ARGS:
    @{{ git }} submodule update --init --recursive -- share
    @{{ uv }} run --project ./share/scripts/just-rust python -m just_rust {{ ARGS }}

# ==============================================================================
# TARGETS
# ==============================================================================

# ------------------------------------------------------------------------------
[doc("(proxy) run `just help build` for more details")]
build *ARGS:
    @just proxy build {{ ARGS }}
```

## Justification

This repo exists because building software is never as simple as running one or two commands, but also there's usually a pattern of commands you can extract out of similar projects.

Python was chosen to give us the best chance that these complex commands will be runnable on all platforms, but unfortunately this means there are other required dependencies (specifically: `python3`, `uv`). Ultimately, I develop software on Linux, so these scripts may not work as intended on other platforms.

**If you find that you cannot run a script for one of my project, let me know!**

I *do* want it to be able to work on multiple platforms.
