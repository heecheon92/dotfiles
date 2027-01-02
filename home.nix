{ config, desktopProfile, lib, pkgs, user, ... }:

let
  dotfiles = "${config.home.homeDirectory}/.dotfiles";
  # Installation policy, not the full registry. Unselected sources stay in dotfiles.
  selectedAgentSkills = {
    chatgpt-review = "handmade/chatgpt-review";
    lantern = "handmade/lantern";
    integration-review = "handmade/integration-review";
    documentation-lifecycle = "handmade/documentation-lifecycle";
    omp-update = "handmade/omp-update";
    tern-update = "handmade/tern-update";
    mermaid = "handmade/mermaid";
    termaid = "handmade/termaid";
    stepwise-explainer = "handmade/stepwise-explainer";
    llm-api-deals = "handmade/llm-api-deals";
    create-readme = "external/github-awesome-copilot/create-readme";
  };
  aerospaceEnabled = desktopProfile == "aerospace";
  neovideScratchCenter = pkgs.callPackage ./packages/neovide-scratch-center.nix { };
in
{
  imports = [
    {
      home.file = lib.mapAttrs' (name: source:
        lib.nameValuePair ".agents/skills/${name}" {
          source = config.lib.file.mkOutOfStoreSymlink
            "${dotfiles}/home/.agents/skills/${source}";
        }) selectedAgentSkills;
    }
  ];

  home.username = user;
  home.homeDirectory = "/Users/${user}";
  home.stateVersion = "26.05";
  home.packages = with pkgs; [
    # cli i use constantly
    ripgrep   # fast search
    fd        # fast find
    fzf       # fuzzy finder
    jq        # json on the command line
    bun       # runtime and package manager for OMP plugins
    python3   # bundled omp-update review checkpoint helper and standalone installer
    fnm       # fast Node version manager, initialized lazily by Zsh
    lazygit
    neovim
    # Neovim language servers, formatters, and linters are provisioned by Mason.
    tree-sitter # parser compiler used by nvim-treesitter
    chafa       # notebook image fallback for terminals without Kitty placeholders
    imagemagick # Snacks image conversion and resizing
    # the font everything renders in
    nerd-fonts.hack
  ];
  fonts.fontconfig.enable = true;
  home.sessionVariables = {
    EDITOR = "nvim";
    VISUAL = "nvim";
  };
  home.sessionPath = [ "$HOME/.local/bin" ];
  # Keep user.name and user.email machine-specific. The company identity
  # remains in this Mac's existing global Git configuration.
  programs.git.enable = true;

  programs.eza = {
    enable = true;
    enableZshIntegration = false;
  };

  programs.zoxide = {
    enable = true;
    enableZshIntegration = false;
  };

  programs.zsh = {
    enable = true;
    # Homebrew's Apple Silicon prefix is stable. Export it directly instead of
    # spawning `brew shellenv` and `path_helper` for every login shell.
    profileExtra = ''
      export HOMEBREW_PREFIX="/opt/homebrew"
      export HOMEBREW_CELLAR="$HOMEBREW_PREFIX/Cellar"
      export HOMEBREW_REPOSITORY="$HOMEBREW_PREFIX"

      typeset -U path infopath
      path=("$HOMEBREW_PREFIX/bin" "$HOMEBREW_PREFIX/sbin" $path)
      infopath=("$HOMEBREW_PREFIX/share/info" $infopath)
      export PATH INFOPATH
    '';
    # Perform a full completion discovery and security audit once per day or
    # after this generated zshrc changes. Reuse the trusted dump otherwise.
    completionInit = ''
      autoload -U compinit

      zcompdump="''${ZDOTDIR:-$HOME}/.zcompdump"
      if [[ ! -s "$zcompdump" \
        || "$HOME/.zshrc" -nt "$zcompdump" \
        || -n "$(/usr/bin/find "$zcompdump" -mmin +1440 -print -quit 2>/dev/null)" ]]; then
        compinit -d "$zcompdump"
      else
        compinit -C -d "$zcompdump"
      fi
      unset zcompdump
    '';
    initContent = lib.mkMerge [
      (lib.mkBefore ''
        # Load Home Manager's generated session variables so home.sessionPath
        # and home.sessionVariables are available in every new zsh shell.
        if [[ -r "${config.home.profileDirectory}/etc/profile.d/hm-session-vars.sh" ]]; then
          source "${config.home.profileDirectory}/etc/profile.d/hm-session-vars.sh"
        fi

        # Keep machine-specific SDK initialization and secrets outside this
        # repository while sharing the portable shell configuration.
        if [[ -r "$HOME/.config/zsh/local.zsh" ]]; then
          source "$HOME/.config/zsh/local.zsh"
        fi

        # API keys are opt-in. An Anthropic key in the environment bills plain
        # `omp` when its login is missing and every `claude -p`, so no shell
        # keeps one, even one inherited from launchd or an older local.zsh.
        # The API-key commands below pass PERSONAL_ANTHROPIC_API_KEY per command.
        unset ANTHROPIC_API_KEY

        # FNM and Conda mutate the current shell and are only needed for their
        # respective runtime workflows. Install lightweight command stubs and
        # initialize each runtime on first use.
        if [[ -r "$HOME/.config/zsh/fnm-lazy.zsh" ]]; then
          source "$HOME/.config/zsh/fnm-lazy.zsh"
        fi
        if [[ -r "$HOME/.config/zsh/conda-lazy.zsh" ]]; then
          source "$HOME/.config/zsh/conda-lazy.zsh"
        fi

        # Keep `cd = z` responsive without paying for zoxide's generated shell
        # integration until the first directory jump. Each stub loads zoxide
        # itself, with no separate helper, because agent harnesses that
        # snapshot shell functions can skip `_`-prefixed helpers. Without
        # zoxide on PATH, z acts as plain `cd` so the alias never breaks it.
        z() {
          if (( ! $+commands[zoxide] )); then
            builtin cd "$@"
            return
          fi
          unfunction z zi 2>/dev/null
          eval "$(zoxide init zsh)" || return
          z "$@"
        }
        zi() {
          if (( ! $+commands[zoxide] )); then
            print -u2 "zoxide is not installed on this machine"
            return 127
          fi
          unfunction z zi 2>/dev/null
          eval "$(zoxide init zsh)" || return
          zi "$@"
        }

        # Agents expect POSIX `cd` and `ls`: zoxide jumps elsewhere when a
        # directory is missing, and eza adds icons to piped output. Keep these
        # aliases out of shells that agent harnesses start.
        if [[ -z "''${AGENT-}''${CLAUDECODE-}''${OMPCODE-}''${CODEX_SANDBOX-}" ]]; then
          alias cd=z
          alias ..='z ..'
          alias ls='eza --icons=always'
        fi
      '')
      (lib.mkAfter ''
        # Register FNM's packaged native completion immediately even when an
        # older completion dump predates the newly installed package.
        if (( $+commands[fnm] )); then
          autoload -Uz _fnm
          compdef _fnm fnm
        fi

        # Keep cached OMP completions available immediately. If their inputs
        # changed, regenerate them only when OMP is first executed.
        if (( $+commands[omp] )); then
          typeset -g _OMP_COMPLETION_DIR="''${XDG_CACHE_HOME:-$HOME/.cache}/zsh"
          typeset -g _OMP_COMPLETION_CACHE="$_OMP_COMPLETION_DIR/omp-completions.zsh"
          typeset -g _OMP_COMPLETION_BINARY="$commands[omp]"
          typeset -gi _OMP_COMPLETION_STALE=0

          if [[ ! -s "$_OMP_COMPLETION_CACHE" \
            || "$_OMP_COMPLETION_BINARY" -nt "$_OMP_COMPLETION_CACHE" \
            || "$HOME/.omp/agent/config.yml" -nt "$_OMP_COMPLETION_CACHE" \
            || "$HOME/.omp/agent/extensions" -nt "$_OMP_COMPLETION_CACHE" ]]; then
            _OMP_COMPLETION_STALE=1
          fi
          [[ -r "$_OMP_COMPLETION_CACHE" ]] && source "$_OMP_COMPLETION_CACHE"

          if (( _OMP_COMPLETION_STALE )); then
            omp_completion_refresh() {
              local completionTmp
              mkdir -p "$_OMP_COMPLETION_DIR"
              completionTmp="$_OMP_COMPLETION_CACHE.tmp.$$"
              if "$_OMP_COMPLETION_BINARY" completions zsh >| "$completionTmp"; then
                mv -f "$completionTmp" "$_OMP_COMPLETION_CACHE"
                source "$_OMP_COMPLETION_CACHE"
              else
                rm -f "$completionTmp"
              fi
              unset _OMP_COMPLETION_DIR _OMP_COMPLETION_CACHE
              unset _OMP_COMPLETION_BINARY _OMP_COMPLETION_STALE
              unfunction omp_completion_refresh
            }
            # Claude Code copies these functions but not the variables. Its
            # shells need no completions, so they only run the command.
            omp() {
              unfunction omp
              if [[ -n "''${_OMP_COMPLETION_BINARY-}" ]]; then
                omp_completion_refresh
              fi
              command omp "$@"
            }
          else
            unset _OMP_COMPLETION_DIR _OMP_COMPLETION_CACHE
            unset _OMP_COMPLETION_BINARY _OMP_COMPLETION_STALE
          fi
        fi

        # These visual helpers do not affect command correctness. Load them
        # once ZLE is ready, after the first prompt is visible.
        _zsh_lazy_load_ui() {
          add-zle-hook-widget -d zle-line-init _zsh_lazy_load_ui

          source ${pkgs.zsh-autosuggestions}/share/zsh-autosuggestions/zsh-autosuggestions.zsh
          ZSH_AUTOSUGGEST_STRATEGY=(history)
          bindkey '^f' autosuggest-accept

          # Load only FZF's official history widget after the first prompt.
          # Keep Ctrl-T and Alt-C unchanged; this integration owns Ctrl-R only.
          local FZF_CTRL_T_COMMAND="" FZF_ALT_C_COMMAND=""
          source ${pkgs.fzf}/share/fzf/key-bindings.zsh

          source ${pkgs.zsh-syntax-highlighting}/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
          ZSH_HIGHLIGHT_HIGHLIGHTERS=(main)

          unfunction _zsh_lazy_load_ui
        }
        autoload -Uz add-zle-hook-widget
        add-zle-hook-widget -Uz zle-line-init _zsh_lazy_load_ui
      '')
    ];
    shellAliases = {
      # cd, .. and ls are defined in initContent, hidden from agent shells.
      la = "eza --long --all --group --icons=always";
      ll = "eza --long --all --group --git --header --icons=always";
      add = "git add .";
      push = "git push";
      pull = "git pull";
      m = "git switch main";
      n = "nvim";
      cc = "claude --permission-mode auto";
      cx = "codex --yolo";
      # OMP by billing route (docs/agents.md, "OMP 결제 경로별 실행 명령").
      # A saved login beats an API key: never /login to a provider a command bills by key.
      # Claude by API key, OpenAI on the Codex plan (log in to Codex only).
      # The key is passed to this command only; it fails if the key is not set.
      omp-anthropic-api = ''ANTHROPIC_API_KEY="''${PERSONAL_ANTHROPIC_API_KEY:?is not set in local.zsh}" omp --profile anthropic-api --config ~/.omp/agent/config.yml'';
      # OpenAI by API key, Claude on the subscription (log in to Anthropic only).
      # Without the Claude key, a missing login fails instead of billing the key.
      omp-openai-api = "env -u ANTHROPIC_API_KEY omp --profile openai-api";
      # Both by API key (never log in).
      omp-api = ''ANTHROPIC_API_KEY="''${PERSONAL_ANTHROPIC_API_KEY:?is not set in local.zsh}" omp --profile api'';
      ob = "omp --config ~/.omp/agent/config-budget.yml";
      oe = "omp --config ~/.omp/agent/config-experimental.yml";
    };
  };

  programs.starship = {
    enable = true;
    settings = {
      add_newline = false;
      palette = "omp_titanium";
      format = ''
        [╭──](titanium)$os$hostname[  ](muted)$directory$git_branch$git_status$cmd_duration
        [╰─](titanium)$character
      '';
      palettes.omp_titanium = {
        titanium = "#8B949E";
        text = "#C9D1D9";
        muted = "#6E7681";
        blue = "#58A6FF";
        purple = "#BC8CFF";
        green = "#56D364";
        red = "#F85149";
        yellow = "#E3B341";
      };
      os = {
        disabled = false;
        style = "blue";
        format = "[$symbol]($style)";
        symbols.Macos = " ";
      };
      hostname = {
        ssh_only = false;
        style = "text";
        format = "[$hostname]($style)";
      };
      directory = {
        style = "blue";
        read_only = " 󰌾";
        read_only_style = "yellow";
        format = "[ $path]($style)[$read_only]($read_only_style)";
        truncation_length = 3;
        truncate_to_repo = true;
      };
      git_branch = {
        symbol = " ";
        style = "purple";
        format = "[  ](muted)[$symbol$branch]($style)";
      };
      git_status = {
        style = "yellow";
        format = "([ $all_status$ahead_behind]($style))";
      };
      cmd_duration = {
        min_time = 1000;
        style = "muted";
        format = "[  $duration]($style)";
      };
      character = {
        success_symbol = "[❯](bold green)";
        error_symbol = "[❯](bold red)";
        vimcmd_symbol = "[❮](bold blue)";
      };
    };
  };

  # Keep WezTerm's live config linked to this repository so its automatic
  # config reload sees edits without needing another rebuild.
  home.file.".config/wezterm/wezterm.lua".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.config/wezterm/wezterm.lua";
  home.file.".config/wezterm/host.lua".text = ''
    return { aerospace = ${lib.boolToString aerospaceEnabled} }
  '';
  home.file.".hammerspoon/init.lua" = lib.mkIf (desktopProfile == "hammerspoon") {
    source = config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.hammerspoon/init.lua";
  };
  home.file.".config/aerospace/aerospace.toml" = lib.mkIf aerospaceEnabled {
    source = config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.config/aerospace/aerospace.toml";
  };
  home.file.".config/sketchybar" = lib.mkIf aerospaceEnabled {
    source = config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.config/sketchybar";
  };
  # Pin the app-glyph font only on hosts running SketchyBar. Update it together with
  # home/.config/sketchybar/plugins/icon_map.sh from the same release.
  home.file."Library/Fonts/sketchybar-app-font.ttf" = lib.mkIf aerospaceEnabled {
    source = pkgs.fetchurl {
      url = "https://github.com/kvndrsslr/sketchybar-app-font/releases/download/v3.0.58/sketchybar-app-font.ttf";
      hash = "sha256-Cbppi7v1pAADoBx7LRFCqGkBDhiAgYGe0vRIIzSYfHo=";
    };
  };
  home.file.".config/nvim".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.config/nvim";
  # Keep iTerm's dedicated Hotkey Window profile version-controlled without
  # committing the application's mutable preferences database.
  home.file."Library/Application Support/iTerm2/DynamicProfiles/hotkey-window.json".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.config/iterm2/hotkey-window.json";
  # Tern replaces settings.json when saving. Sync it explicitly as a local file.
  home.file.".local/bin/tern-config-sync".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/bin/tern-config-sync.py";
  # Read-only view of every Tern pane's directory and foreground program.
  home.file.".local/bin/tern-state".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/bin/tern-state.py";
  home.file."Library/Application Support/Tern/themes/monokai-chat.css".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.config/tern/themes/monokai-chat.css";
  home.file.".config/zsh/fnm-lazy.zsh".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.config/zsh/fnm-lazy.zsh";
  home.file.".config/zsh/conda-lazy.zsh".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.config/zsh/conda-lazy.zsh";
  # Expose the personal AeroSpace helper through the shared user command path
  # only on hosts that use the AeroSpace desktop profile.
  home.file.".local/bin/aerospace-cycle-layout" = lib.mkIf aerospaceEnabled {
    source = config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/bin/aerospace-cycle-layout";
  };
  home.file.".local/bin/neovide-scratch" = lib.mkIf aerospaceEnabled {
    executable = true;
    text = ''
      #!/bin/bash
      exec /bin/bash "${dotfiles}/home/bin/neovide-scratch" \
        "${neovideScratchCenter}/bin/neovide-scratch-center" "${pkgs.neovim}/bin/nvim"
    '';
  };
  # Agent rule for AeroSpace hosts only: Secure Input blocks its Option
  # shortcuts. Claude Code and OMP load extra rule files; the others read only
  # the shared AGENTS.md.
  home.file.".claude/rules/aerospace-secure-input.md" = lib.mkIf aerospaceEnabled {
    source = config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.agents/rules/aerospace-secure-input.md";
  };
  home.file.".omp/agent/rules/aerospace-secure-input.md" = lib.mkIf aerospaceEnabled {
    source = config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.agents/rules/aerospace-secure-input.md";
  };
  home.file.".codex/AGENTS.md".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/AGENTS.md";
  home.file.".claude/CLAUDE.md".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/AGENTS.md";
  # settings.json runs this script for the Claude Code status line.
  home.file.".claude/statusline-command.sh".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.claude/statusline-command.sh";
  home.file.".gemini/GEMINI.md".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/AGENTS.md";
  home.file.".config/opencode/AGENTS.md".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/AGENTS.md";
  # The registry catalog remains available alongside the selected flat skill links.
  # Unlisted machine-local skills remain untouched.
  home.file.".agents/skills/README.md".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.agents/skills/README.md";
  # Keep OMP credentials, databases, sessions, and logs local. Link only
  # portable authored configuration and extensions.
  home.file.".omp/agent/AGENTS.md".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/AGENTS.md";
  home.file.".omp/agent/APPEND_SYSTEM.md".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/APPEND_SYSTEM.md";
  home.file.".omp/agent/config.yml".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.omp/agent/config.yml";
  # Manage only the named profile's settings; its credentials and sessions stay local.
  home.file.".omp/profiles/anthropic-api/agent/config.yml".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/profiles/anthropic-api/agent/config.yml";
  # One source of truth: translate model selectors, not provider-specific settings.
  # Both profiles send OpenAI requests to the API; they differ only in their logins.
  home.file.".omp/profiles/openai-api/agent/config.yml".text =
    builtins.replaceStrings [ "openai-codex/" ] [ "openai/" ]
      (builtins.readFile ./home/.omp/agent/config.yml);
  home.file.".omp/profiles/api/agent/config.yml".text =
    config.home.file.".omp/profiles/openai-api/agent/config.yml".text;
  home.file.".omp/agent/MODEL-ROUTING.md".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/MODEL-ROUTING.md";
  # Per-model prompt additions. Each profile looks in its own folder, so the
  # API-key profiles need the link too. Requires OMP 19.8.7 or later.
  home.file.".omp/agent/model-instructions".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/model-instructions";
  home.file.".omp/profiles/anthropic-api/agent/model-instructions".source =
    config.home.file.".omp/agent/model-instructions".source;
  home.file.".omp/profiles/openai-api/agent/model-instructions".source =
    config.home.file.".omp/agent/model-instructions".source;
  home.file.".omp/profiles/api/agent/model-instructions".source =
    config.home.file.".omp/agent/model-instructions".source;
  home.file.".omp/agent/models.yml".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.omp/agent/models.yml";
  home.file.".omp/profiles/anthropic-api/agent/models.yml".source =
    config.home.file.".omp/agent/models.yml".source;
  home.file.".omp/profiles/openai-api/agent/models.yml".source =
    config.home.file.".omp/agent/models.yml".source;
  home.file.".omp/profiles/api/agent/models.yml".source =
    config.home.file.".omp/agent/models.yml".source;
  home.file.".omp/agent/config-budget.yml".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/config-budget.yml";
  home.file.".omp/agent/config-experimental.yml".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/config-experimental.yml";
  home.file.".omp/agent/config-ultra.yml".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/config-ultra.yml";
  home.file.".omp/agent/themes".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.omp/agent/themes";
  home.file.".omp/agent/agents/fast-task.md".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/agents/fast-task.md";
  home.file.".omp/agent/agents/docs-writer.md".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/agents/docs-writer.md";
  home.file.".omp/agent/agents/web-operator.md".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/agents/web-operator.md";
  home.file.".omp/agent/agents/ui-ux-specialist.md".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/agents/ui-ux-specialist.md";
  home.file.".omp/agent/agents/ui-ux-implementer.md".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/agents/ui-ux-implementer.md";
  # The /rc command and, in the directory next to it, the script it runs.
  home.file.".omp/agent/commands/rc.md".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/commands/rc.md";
  home.file.".omp/agent/commands/rc".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/commands/rc";
  home.file.".omp/agent/extensions/model-service-tier.ts".source =
    config.lib.file.mkOutOfStoreSymlink
      "${dotfiles}/home/.omp/agent/extensions/model-service-tier.ts";
  # The previous generation linked this whole directory into the repository.
  # Replace only that known symlink before Home Manager creates child links.
  home.activation.preparePiExtensions =
    lib.hm.dag.entryBetween [ "linkGeneration" ] [ "writeBoundary" ] ''
      piExtensionsRepoDir="${dotfiles}/home/.pi/agent/extensions"
      piExtensionsLocalDir="${config.home.homeDirectory}/.pi/agent/extensions"

      if [[ -L "$piExtensionsLocalDir" ]] \
        && [[ "$(realpath "$piExtensionsLocalDir")" == "$(realpath "$piExtensionsRepoDir")" ]]; then
        run rm "$piExtensionsLocalDir"
        run mkdir -p "$piExtensionsLocalDir"
      fi
    '';

  # Keep Pi's credential, runtime state, and generated integrations local by
  # linking only authored files and directories.
  home.file.".pi/agent/themes".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.pi/agent/themes";
  home.file.".pi/agent/extensions/calm".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.pi/agent/extensions/calm";
  home.file.".pi/agent/extensions/prompt-prefix.ts".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.pi/agent/extensions/prompt-prefix.ts";
  home.file.".pi/agent/models.json".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.pi/agent/models.json";
  home.file.".pi/agent/settings.json".source =
    config.lib.file.mkOutOfStoreSymlink "${dotfiles}/home/.pi/agent/settings.json";

  # Convert only the previous repository-owned directory link. The active
  # directory now contains the shared source link and a generated host module.
  home.activation.prepareWeztermConfig =
    lib.hm.dag.entryBetween [ "linkGeneration" ] [ "writeBoundary" ] ''
      weztermDir="${config.home.homeDirectory}/.config/wezterm"
      if [[ -L "$weztermDir" ]] \
        && [[ "$(realpath "$weztermDir")" == "$(realpath "${dotfiles}/home/.config/wezterm")" ]]; then
        run rm "$weztermDir"
        run mkdir -p "$weztermDir"
      fi
    '';

  # Claude Code saves settings by writing next to the first symlink target and
  # renaming it into place, so it writes through only one link. A Home Manager
  # link crosses the read-only Nix store first and gets replaced by a regular
  # file, so link straight to the repository file instead.
  home.activation.linkClaudeSettings =
    lib.hm.dag.entryAfter [ "linkGeneration" ] ''
      claudeSettingsSource="${dotfiles}/home/.claude/settings.json"
      claudeSettings="${config.home.homeDirectory}/.claude/settings.json"

      if [[ "$(readlink "$claudeSettings" 2>/dev/null)" != "$claudeSettingsSource" ]]; then
        if [[ -f "$claudeSettings" && ! -L "$claudeSettings" ]] \
          && ! cmp -s "$claudeSettings" "$claudeSettingsSource"; then
          claudeSettingsBackup="$claudeSettings.before-direct-link.$(date +%Y%m%d-%H%M%S)"
          run mv "$claudeSettings" "$claudeSettingsBackup"
          echo "Claude settings differed from the repository; kept them at $claudeSettingsBackup"
        fi
        run mkdir -p "$(dirname "$claudeSettings")"
        run ln -sfn "$claudeSettingsSource" "$claudeSettings"
      fi
    '';
}
