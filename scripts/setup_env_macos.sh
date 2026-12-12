#!/usr/bin/env sh

[ -n "$HOME" ] || return 1 2>/dev/null || exit 1

if [ -n "$HU57_PR0F1L3" ]; then
    profile_path=$HU57_PR0F1L3
elif [ -n "$SHELL" ] && [ "$(basename "$SHELL")" = zsh ]; then
    profile_path=$HOME/.zshrc
elif [ -n "$SHELL" ] && [ "$(basename "$SHELL")" = bash ]; then
    profile_path=$HOME/.bash_profile
elif [ -n "$SHELL" ]; then
    profile_path=$HOME/.profile
elif [ -n "$ZSH_VERSION" ]; then
    profile_path=$HOME/.zshrc
elif [ -n "$BASH_VERSION" ]; then
    profile_path=$HOME/.bash_profile
else
    profile_path=$HOME/.profile
fi

printf 'HU57_535510N_1D: '
IFS= read -r HU57_535510N_1D

[ -n "$HU57_535510N_1D" ] || return 1 2>/dev/null || exit 1

export HU57_535510N_1D

shell_quote() {
    printf "%s" "$1" | sed "s/'/'\\\\''/g; 1s/^/'/; \$s/\$/'/"
}

temp_file=$(mktemp "${TMPDIR:-/tmp}/hu57_env.XXXXXX") || return 1 2>/dev/null || exit 1

if [ -f "$profile_path" ]; then
    awk '
        /^export HU57_535510N_1D=/ { next }
        { print }
    ' "$profile_path" > "$temp_file" || {
        rm -f "$temp_file"
        return 1 2>/dev/null || exit 1
    }
else
    : > "$temp_file" || return 1 2>/dev/null || exit 1
fi

printf 'export HU57_535510N_1D=%s\n' "$(shell_quote "$HU57_535510N_1D")" >> "$temp_file"

mv "$temp_file" "$profile_path" || {
    rm -f "$temp_file"
    return 1 2>/dev/null || exit 1
}
