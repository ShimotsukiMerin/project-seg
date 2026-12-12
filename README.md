# project-seg

We are two commits away from a major breakthrough to be used for peaceful purposes 🐧 
Istg it will only be used for research, and will certainly never be used for attacking H... oh boy 🐧🐧🐧

## Project Structure

```text
.
├── requirements/
│   └── build.txt              # Build-only dependencies
├── scripts/
│   ├── build_windows.bat      # Windows Nuitka onefile build wrapper
│   ├── build_windows.py       # Windows Nuitka build script
│   ├── build_linux.sh         # Linux Nuitka onefile build script
│   ├── build_macos.sh         # macOS Nuitka onefile build script
│   ├── setup_env_windows.bat  # Windows helper for setup
│   ├── setup_env_linux.sh     # Linux helper for setup
│   └── setup_env_macos.sh     # macOS helper for setup
├── src/
│   ├── main.py                # CLI entry point
│   └── modules/
│       ├── __init__.py
│       ├── client.py          # HTTP GET client
│       ├── commands.py        # Subcommand handlers & arg parsing
│       ├── config.py          # .env loader & configuration getters
│       ├── decrypt.py         # Pure-Python AES-128-GCM decryptor
│       ├── env.py             # Credential lookup & environment setup
│       └── parser.py          # Response normalization & table formatting
├── .env                       # Local environment variables
└── .gitignore
```

## Setup and Usage

If you are a dev, go find it urself or ask Gehihi its fucking 2026 bro


## Disclaimer

This issue was reported and fixed. Even if it hadn't been, all sensitive values required to make this work have been removed.

The repo was posted for archived and educational purposes only.
