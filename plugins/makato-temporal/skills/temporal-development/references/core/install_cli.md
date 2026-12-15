# How to install Temporal CLI

Use only after selecting the CLI/server route and authorizing installation. Respect the
project's pinned CLI version or agree on a target version first. The package-manager
defaults and `latest` archive links below are appropriate only when latest was selected;
otherwise use the matching version's installation instructions. Do not install or
upgrade CLI tools for SDK-only review or documentation advice.

## macOS

### Via homebrew

```bash
brew install temporal
```

### Via tarball download

- [Darwin amd64](https://temporal.download/cli/archive/latest?platform=darwin&arch=amd64)
- [Darwin arm64](https://temporal.download/cli/archive/latest?platform=darwin&arch=arm64)

Extract any downloaded archive and add the `temporal` binary to your `PATH`.

## Linux

Homebrew (if available), Snap, or tarball download:

```bash
brew install temporal
# or
snap install temporal
```

- [Linux amd64](https://temporal.download/cli/archive/latest?platform=linux&arch=amd64)
- [Linux arm64](https://temporal.download/cli/archive/latest?platform=linux&arch=arm64)

Extract any downloaded archive and add the `temporal` binary to your `PATH`.

## Windows

Download the tarballs:

- [Windows amd64](https://temporal.download/cli/archive/latest?platform=windows&arch=amd64)
- [Windows arm64](https://temporal.download/cli/archive/latest?platform=windows&arch=arm64)

Extract the archive and add the `temporal.exe` binary to your `PATH`.

## Docker

```bash
docker run --rm temporalio/temporal --help
```

## `tcld` (Temporal Cloud CLI)

Only needed for Cloud-connected development (managing Cloud namespaces, API keys, etc.).

Homebrew:

```bash
brew install temporalio/brew/tcld
```
