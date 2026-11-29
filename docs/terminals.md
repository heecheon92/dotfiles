# 터미널과 셸

호스트별 터미널 단축키, Tern 설정, 스크래치 셸과 Zsh 기록 검색을 설명합니다.
사용을 중단하는 중인 Herdr가 rebuild에 남기는 동작과 Radar 제거 절차도 여기에
둡니다. 이 문서의 저장소 경로와 `./rebuild.sh` 명령은 모두 저장소 루트를
기준으로 합니다.

## 호스트별 터미널 전역 단축키

`MacBook-Pro`에서는 Home Manager가 `home/.hammerspoon/init.lua`를 연결하고
Hammerspoon이 로그인할 때 자동 실행됩니다. 물리 키 코드 기반 `Ctrl+\``는 실행
중인 Tern이 앞에 있으면 숨깁니다. 뒤에 있으면 Tern을 활성화한 뒤 주 창을
마우스 포인터가 있는 화면 중앙으로 옮깁니다. 종료된 Tern을 새로 실행하지는
않습니다. 단축키 변경 후 Hammerspoon 메뉴에서 Reload Config를 선택합니다.
WezTerm은 비교·복귀용으로 설치와 설정을 유지합니다.
새 Mac에서는 Hammerspoon에 macOS 손쉬운 사용 권한을 한 번 허용해야
합니다. 이 프로필은 AeroSpace, SketchyBar, Borders와 그에 딸린 탭·폰트·Spaces
설정을 적용하지 않으며 macOS 메뉴 막대를 전체 화면에서도 표시합니다.

두 호스트 모두 공통 `home/.config/wezterm/wezterm.lua`를 개별 파일로 연결하고
rebuild가 로컬 `~/.config/wezterm/host.lua`를 생성합니다. 이 생성 파일은
`return { aerospace = true }` 또는 `return { aerospace = false }`를 제공하므로
직접 편집하지 말고 호스트 동작은 `flake.nix`의 `desktopProfile`에서 선택합니다.

iTerm의 기존 Hotkey Window 프로필은
`home/.config/iterm2/hotkey-window.json`에서 Dynamic Profile로 계속 관리하며,
보조 터미널 단축키로 `Ctrl+Option+\``를 사용합니다. Home Manager가 iTerm의
`DynamicProfiles` 디렉터리를 링크하며, 변경은 `./rebuild.sh`로 적용합니다.
왼쪽 Option은 `Esc+`, 오른쪽 Option은 `Normal`로 유지합니다.

## Tern 설정

Tern은 Preferences를 저장할 때 `settings.json`을 새 파일로 교체하므로, 이
파일은 symlink가 아니라 각 Mac의 일반 파일로 둡니다.

- 공유 원본: `home/.config/tern/settings.json` (Git으로 추적)
- 로컬 활성 파일: `~/Library/Application Support/Tern/settings.json` (Tern이 읽고 씀)
- 동기화 기준점: `${XDG_STATE_HOME:-~/.local/state}/tern-config-sync/base.json`
  (Mac마다 따로 두며 커밋하지 않음)

두 파일 사이의 이동은 `tern-config-sync`를 직접 실행할 때만 일어납니다.
`./rebuild.sh`, Tern 실행, Git 명령은 설정을 동기화하지 않습니다. Home
Manager는 `themes/monokai-chat.css` 링크와 `~/.local/bin/tern-config-sync`
명령 링크만 관리합니다. Tern 설치 자체는 관리하지 않으며, 같은 디렉터리의
daemon 상태, 계정 정보, 잠금 파일과 agent runtime은 로컬에 남깁니다.

어두운 테마 `monokai-chat`은 OMP의 `monokai-custom`을 가져오고, Spine과 Reader 채팅
레이아웃에 같은 Monokai 색상(답변의 제목·굵은 글씨·인라인 코드, 입력창 상태 줄)을
입힙니다. 각 레이아웃의 배치와 크기는 Tern 기본값 그대로이며 Console 레이아웃은
건드리지 않습니다. 세부 색상은 `home/.config/tern/composer-styling.md`에 정리되어
있습니다. 시스템의 밝은 모드에서도 같은 채팅 색상을 쓰도록 `theme_light`와
`theme_dark`를 모두 `monokai-chat`으로 지정합니다. 화면이 어둡게 보여도 밝은 모드용
설정을 사용 중일 수 있습니다. OMP 테마를 다시 직접 따르려면 두 값을 제거하고
Tern의 **Reload settings**를 실행합니다.

터미널 글꼴은 `Berkeley Mono, Herdr Agent Icons Max` 순서로 지정합니다.
Tern의 기본 Berkeley Mono를 일반 텍스트에 유지하고, 뒤의 fallback은 Herdr 전용
아이콘 글꼴입니다. 이 아이콘 글꼴은 각 Mac에 별도로 설치되어 있어야 합니다.

### 설정 동기화

옵션 없이 실행하면 아무것도 바꾸지 않고 계획만 보여 줍니다. 항상 먼저 미리
보고, 내용이 맞을 때만 적용합니다.

```sh
tern-config-sync            # 미리 보기: 파일을 바꾸지 않음
tern-config-sync --apply    # 충돌이 없는 계획을 양쪽 파일에 적용
```

rebuild 전이라 명령이 아직 없으면 저장소 루트에서 스크립트를 직접 실행합니다.
동작은 같습니다.

```sh
python3 home/bin/tern-config-sync.py
python3 home/bin/tern-config-sync.py --apply
```

동기화는 양방향입니다. 기준점 이후 로컬에서만 바뀐 값은 공유 원본으로,
공유 원본에서만 바뀐 값은 로컬 파일로 갑니다. 서로 다른 키를 양쪽에서 각각
바꾼 경우에는 둘 다 반영됩니다. 값 삭제도 변경으로 전달되며 `null`로 바꾸는
것과는 구별됩니다. 배열(`widgets`)은 통째로 한 값으로 취급합니다.

종료 코드는 다음과 같습니다.

| 코드 | 뜻 |
| --- | --- |
| `0` | 미리 보기 완료 또는 적용 성공 |
| `1` | 해결하지 않은 충돌이 있음. 아무 파일도 바꾸지 않음 |
| `2` | 안전하지 않거나 잘못된 입력, 잘못된 옵션, 또는 적용 중 오류 |

입력 검증에서 걸린 `2`는 적용을 시작하기 전이므로 어떤 파일도 바뀌지 않습니다.
반면 `--apply`가 파일을 쓰는 도중에 I/O 오류가 나거나 다른 프로그램이 같은
파일을 바꾸면 일부 파일만 교체된 채 `2`로 끝날 수 있습니다. 여러 파일을 한
번에 되돌리는 기능은 없고, 기준점은 마지막에 기록합니다. 이때는 오류 메시지를
읽고 미리 보기를 다시 실행해 현재 상태를 확인하세요. 같은 명령을 그대로 다시
실행하거나 이미 바뀐 파일을 손으로 되돌리지 마세요.

#### 충돌 해결

같은 키를 양쪽에서 다르게 바꾸면 충돌입니다. 도구는 어느 쪽이 맞는지 추측하지
않으며, 충돌이 하나라도 남아 있으면 `--apply`는 충돌하지 않는 변경까지 포함해
아무것도 쓰지 않습니다. 미리 보기에 나온 JSON pointer마다 어느 쪽을 남길지
지정합니다.

```sh
# 글꼴은 이 Mac의 값을, 커서 trail은 저장소의 값을 남기는 예
tern-config-sync --prefer-local /font_family --prefer-shared /cursor/trail
tern-config-sync --prefer-local /font_family --prefer-shared /cursor/trail --apply
```

- `--prefer-local`은 이 Mac의 값을, `--prefer-shared`는 저장소의 값을 양쪽에
  남깁니다. 둘 다 여러 번 쓸 수 있고 미리 보기와 적용에서 똑같이 동작합니다.
- pointer는 아래 목록의 개별 키를 정확히 가리켜야 합니다. `/cursor`처럼 상위
  객체를 지정해 하위 키를 한꺼번에 고를 수는 없습니다.
- 먼저 `--apply` 없이 같은 옵션으로 결과를 확인한 뒤 `--apply`를 붙이세요.

#### 동기화하는 키

옮겨도 안전하다고 확인한 키만 동기화합니다.

| JSON pointer | 제한 |
| --- | --- |
| `/theme_dark`, `/theme_light` | |
| `/ui_font`, `/font_family`, `/font_size` | |
| `/layout`, `/tab_slide`, `/composer_text`, `/surface_chat` | |
| `/copy_on_select` | |
| `/cursor/shape`, `/cursor/programs`, `/cursor/smooth_blink`, `/cursor/trail`, `/cursor/pulse` | |
| `/pane_headers` | |
| `/widgets` | `{ "id": "…" }`처럼 `id`만 가진 항목의 배열. 배열 전체가 한 값 |
| `/surface_tab_width` | 코드의 탭 간격(칸 수)이며 창 크기가 아님 |
| `/file_tree/open` | |
| `/git/external_editor` | `nvim`처럼 실행 파일 이름만. 경로나 인자가 붙은 명령은 제외 |
| `/agents/auto_acp` | |
| `/keybinds/<단축키>` | 단축키마다 따로 동기화. 값은 `new_session` 같은 기본 제공 동작 이름 또는 그런 이름의 배열 |

단축키 pointer는 RFC 6901 표기를 따르므로 키 이름의 `/`는 `~1`, `~`는 `~0`으로
씁니다. 예를 들어 `cmd+/`는 `/keybinds/cmd+~1`입니다. 텍스트 입력·사용자
정의·플러그인 동작을 가진 단축키와 인식하지 못한 단축키 표기는 양쪽 모두
그대로 두고 동기화하지 않습니다. 위 표의 키라도 값이 지원하지 않는 형태이면
도구는 값을 출력하지 않고 해당 pointer만 알린 뒤 종료 코드 `2`로 멈춥니다.
나중에 표에 추가된 키는 그 키에 한해 첫 실행처럼 비교합니다.

목록에 없는 필드는 어느 방향으로도 옮기지 않습니다. `/prefs_width`,
`/file_tree/width` 같은 창·패널 크기는 Mac마다 따로 유지하므로, 저장소에 이미
있는 크기 값은 그대로 남고 로컬 값도 바뀌지 않습니다. 비밀값, 호스트 경로,
runtime 상태와 Tern이 로컬 파일에 추가한 알 수 없는 필드도 그대로 보존되며
저장소로 올라가지 않습니다. 새 키를 공유하려면 `home/bin/tern-config-sync.py`의
허용 목록을 고치고 이 표를 함께 갱신합니다.

#### 이 Mac에서 처음 실행할 때

기준점 파일이 없으면 첫 실행입니다. 상황에 따라 다음처럼 동작합니다.

- **로컬 파일이 없음:** 공유 원본의 동기화 대상 키로 로컬 파일을 새로 만듭니다.
  크기 값은 넣지 않으므로 Tern 기본값으로 시작합니다.
- **두 파일이 모두 있음:** 값이 같은 키는 그대로 기준점으로 삼습니다. 값이
  다른 키는 한쪽에만 있는 경우까지 모두 충돌로 보고합니다. 처음에는 어느 쪽이
  최신인지 알 수 없기 때문이며, 키마다 `--prefer-local` 또는 `--prefer-shared`로
  직접 고릅니다.
- **로컬 파일이 예전 Home Manager symlink임:** 아래 이전 절차를 따릅니다.

적용이 한 번 성공하면 기준점이 기록되고, 그 뒤로는 한쪽에서만 바뀐 값이 충돌
없이 전달됩니다. 기준점에는 설정 값 자체가 아니라 키별 digest만 들어 있습니다.
`base.json`을 직접 고치거나 지우지 마세요. 지우면 다시 첫 실행으로 취급되어
서로 다른 값이 모두 충돌로 나옵니다.

출력은 `local /copy_on_select: true -> false`처럼 바뀌는 쪽, pointer, 이전 값과
새 값을 한 줄씩 보여 줍니다. 도구가 알지 못하는 사용자 지정 문자열(글꼴·테마
이름 등)은 `<custom value hidden>`으로 가리고, 키가 없는 쪽은 `<absent>`, 값이
`null`인 쪽은 `null`로 구분해 표시합니다. 바꿀 것이 없으면
`Already in sync.`만 출력합니다.

#### 예전 symlink 방식에서 옮기기

이전에는 Home Manager가 로컬 `settings.json`을 저장소 파일로 연결했습니다. 이
링크를 쓰던 Mac에서는 **rebuild보다 먼저** 동기화를 적용해야 현재 설정을 잃지
않습니다.

```sh
cd ~/.dotfiles   # 이 Mac의 dotfiles 체크아웃 위치
git pull --ff-only

# 1. 현재 상태 확인: symlink인지 일반 파일인지
ls -l "$HOME/Library/Application Support/Tern/settings.json"

# 2. 미리 보기 후 적용. 명령 링크가 아직 없으므로 스크립트를 직접 실행
python3 home/bin/tern-config-sync.py
python3 home/bin/tern-config-sync.py --apply

# 3. 일반 파일이 되었는지 확인한 뒤 rebuild
ls -l "$HOME/Library/Application Support/Tern/settings.json"
./rebuild.sh
```

`--apply`는 저장소의 공유 원본을 가리키는 예전 링크를 같은 내용의 일반 파일로
바꿉니다. 링크가 가리키던 저장소 파일은 그대로 남으며 별도 백업 파일은 만들지
않습니다. 다른 곳을 가리키는 symlink는 건드리지 않고 종료 코드 `2`로
거부합니다. 그때는 링크 대상을 직접 확인하고 정리한 뒤 다시 실행하세요.

순서가 중요한 이유는 rebuild가 예전 Home Manager 링크를 지우기 때문입니다.
먼저 적용해 일반 파일로 바꿔 두면 rebuild는 그 파일을 건드리지 않습니다.
링크가 남은 채로 rebuild하면 로컬 파일이 사라지고, 다음 적용 때 공유 원본의
동기화 대상 키만으로 새로 만들어져 이 Mac의 크기 값은 이어지지 않습니다.
전환한 뒤에는 이전 Home Manager generation으로 되돌리지 마세요. 예전 설정이
링크를 다시 만들려 합니다.

Tern이 이미 링크를 일반 파일로 바꿔 놓은 Mac은 "두 파일이 모두 있음" 경우와
같고, rebuild는 그 일반 파일을 그대로 둡니다. 예전 rebuild가 남긴
`settings.json.before-home-manager.<날짜-시각>.<PID>` 백업은 도구가 읽거나
지우지 않습니다. 그 안에만 남은 설정이 있으면 직접 확인해 옮기세요.

#### 실행 중인 Tern

도구는 Tern을 재시작하거나 다시 불러오게 하지 않습니다. 적용으로 로컬 파일이
바뀌었으면 Tern에서 **Reload settings**를 실행해 반영합니다. 실행 중인 Tern이
Preferences를 저장하면 로컬 파일이 다시 바뀌므로, 미리 보기와 적용 사이에
Preferences를 건드렸다면 미리 보기부터 다시 하세요. Tern이 적용 전의 값을
메모리에 들고 있다가 파일을 덮어쓰는지는 확인되지 않았습니다. 적용 후 값이
되돌아갔다면 다시 미리 보기를 실행하면 그 차이가 로컬 변경으로 나타납니다.

#### 다른 Mac과 공유하기

도구는 Git을 실행하지 않습니다. 적용으로 공유 원본이 바뀌었을 때만 직접
검토하고 커밋합니다.

```sh
# 설정을 바꾼 Mac
tern-config-sync && tern-config-sync --apply
git diff -- home/.config/tern/settings.json
git add home/.config/tern/settings.json
git commit -m "Update shared Tern settings"
git push

# 받는 Mac
git pull --ff-only
tern-config-sync && tern-config-sync --apply
```

받는 Mac에서도 `git pull`만으로는 Tern 설정이 바뀌지 않습니다. 적용한 뒤
Tern에서 **Reload settings**를 실행하세요.

#### 하지 말아야 할 것

- 로컬 `settings.json`을 저장소 파일로 다시 symlink하지 않습니다. Tern이 저장할
  때 링크가 끊어져 같은 문제가 반복됩니다.
- 한쪽 파일을 다른 쪽에 통째로 복사하지 않습니다. 크기 값과 로컬 전용 필드가
  섞이고 기준점과 어긋납니다.
- `base.json`과 `/nix/store` 아래의 생성 파일을 직접 편집하지 않습니다.
- `TERN_CONFIG_DIR`로 전체 상태 디렉터리를 저장소에 옮기지 않습니다.

공유 원본을 편집기로 직접 고치는 것은 괜찮습니다. 그 변경은 다음
`tern-config-sync --apply` 때 로컬 파일로 전달됩니다.

Tern의 릴리스 검토와 안전한 업데이트 절차는
[`tern-update`](../home/.agents/skills/handmade/tern-update/README.md)를
사용합니다. 공유 검토 기록은 이 Mac의 설치·실행 버전이나 호환성 확인을
뜻하지 않습니다. 실제 설치 관리자의 업데이트 경로를 별도로 확인하며, 실행
중인 Tern·daemon 재시작이나 OMP 및 플러그인 업데이트는 별도 권한이 필요합니다.
Tern 업데이트 뒤에는 설정 링크를 다시 만들지 않고 `tern-config-sync` 미리
보기로 동기화 상태만 확인합니다. 경로·크기·비밀값 등 머신별 데이터는 동기화
대상이 아닙니다.

## Herdr 잔여 설정

Herdr는 사용을 중단하는 중이지만 설정은 아직 저장소에 남아 있습니다. 설정을
제거하기 전까지 `configuration.nix`는 Homebrew의 `herdr` 패키지를 설치하고,
`./rebuild.sh`는 실행할 때마다 다음을 수행합니다.

- `home/bin/sync-herdr-config.py`가 `home/.config/herdr/config.toml`의 공통 key
  binding과 `home/.config/herdr/sidebar-overrides.toml`의 스타일을 머신 로컬
  `~/.config/herdr/config.toml`에 병합합니다. 활성 파일은 링크가 아닌 일반
  파일이며, 없으면 새로 만듭니다. 로컬에서 바꾸거나 삭제한 binding은 유지합니다.
- 기존 활성 파일의 최초 원본을 `~/.config/herdr/config.toml.before-dotfiles-sync`에
  권한 `0600`으로 한 번만 백업하고, 마지막으로 관리한 binding을
  `~/.config/herdr/config.toml.dotfiles-keys.json`에 기록합니다. 두 파일과 활성
  설정은 저장소에 추가하지 않습니다.
- `~/.config/herdr/plugin-sources.txt`를 저장소 파일에 연결합니다. 플러그인을
  설치하거나 제거하지는 않습니다.
- `herdr` 실행 파일이 있으면, 실행 중인 서버가 CLI와 호환될 때
  `herdr server reload-config`를 실행하고 `home.nix`에 선언된 integration
  (`claude`, `codex`, `omp`, `opencode`, `pi`)을 설치하거나 갱신한 뒤 그 목록을
  `~/.config/herdr/nix-managed-integrations`에 기록합니다. 실행 파일이 없으면
  경고만 출력하고 계속합니다.

rebuild는 Herdr 서버를 종료하지 않습니다. 서버를 종료하면 모든 pane 프로세스가
끝나기 때문입니다. 서버가 호환되지 않아 reload를 건너뛰었다는 경고가 나오면
작업을 저장한 뒤 직접 Herdr를 종료·재시작하세요.

`Herdr Agent Icons Max` 글꼴 이름은 위 Tern 설정 외에
`home/.config/wezterm/wezterm.lua`의 fallback과
`home/.config/iterm2/hotkey-window.json`의 **Special Exceptions**에도 남아
있습니다.

### Radar 제거

Radar 플러그인을 제거할 때는 아래 순서를 따릅니다. `plugin-sources.txt`에서
항목만 지우거나 `herdr plugin uninstall`만 실행하면 Radar가 수정한 설정과 사용자
폰트가 남습니다.

1. `~/.config/herdr/config.toml`을 백업하고 현재 설치 정보와 설정 경로를
   확인합니다. 기존 Herdr 세션이나 다른 플러그인 디렉터리는 삭제하지 마세요.

   ```sh
   herdr plugin list --plugin hhdebb.herdr-radar --json
   herdr plugin config-dir hhdebb.herdr-radar
   ```

2. 체크아웃이 남아 있을 때 다음 순서로 실행합니다.

   ```sh
   herdr plugin action invoke hhdebb.herdr-radar.unconfigure
   herdr plugin action invoke hhdebb.herdr-radar.uninstall-font
   herdr plugin uninstall hhdebb.herdr-radar
   ```

   `unconfigure`가 Radar 관리 블록을 제거하고 변경 전 설정을 Radar 상태
   디렉터리의 `backups/`에 보관합니다. `state-stop`만으로는 이 정리가 끝나지
   않습니다. `uninstall-font`가 사용 중인 폰트를 삭제하지 못하면 해당 터미널을
   종료한 뒤 다시 확인하세요.

3. 위 명령이 자동으로 지우지 않는 연결을 직접 정리합니다.

   - `config.toml`: `hhdebb.herdr-radar.settings`를 호출하는 `prefix+comma` 항목
     등 Radar 전용 단축키를 제거합니다. 다른 단축키와 테마 설정은 유지합니다.
   - `home/.config/wezterm/wezterm.lua`: `Herdr Agent Icons Max` fallback을
     제거하고 기본 `Hack Nerd Font Mono`는 유지합니다.
   - `plugin-sources.txt`: `hhdebb/herdr-radar` 설치 항목을 주석 처리하고 GitHub
     URL과 plugin ID는 참고 기록으로 남깁니다.

4. 완전히 지우려면 복구가 필요 없는지 확인한 뒤 **Radar 전용** 디렉터리만
   정리합니다. `plugin uninstall`은 이 디렉터리를 지우지 않습니다. 기본 경로는
   아래와 같으며, 경로를 재정의했다면 1번의 조회 결과를 우선합니다.

   - 설정: `~/.config/herdr/plugins/config/hhdebb.herdr-radar`
   - 상태·캐시·설정 백업: `~/.local/state/herdr/plugins/hhdebb.herdr-radar`

5. 플러그인 목록에 Radar가 없는지, 설정이 유효한지, 재로딩이 성공하는지
   확인합니다. Herdr 서버를 종료할 필요는 없습니다.

   ```sh
   herdr plugin list --plugin hhdebb.herdr-radar --json
   herdr config check
   herdr server reload-config
   ```

## 스크래치 셸

`~/.config/zsh/scratch`는 기본 `~/.zprofile`과 `~/.zshrc` 대신 쓰는 경량 Zsh
프로필입니다. 사용을 중단하는 중인 Herdr의 스크래치 터미널용으로 만들었고,
[`ZSH_PERFORMANCE.md`](../ZSH_PERFORMANCE.md)에서 시작 성능의 비교 기준으로도 씁니다.
일반 셸은 FNM, 스크래치 셸은 롤백 기준으로 기존 NVM을 사용하며 어느 쪽도
Node 관리자를 시작 시 초기화하지 않습니다. 일반 셸은 `fnm`, Node 패키지
명령, 관리되는 전역 CLI 중 하나를 처음 실행할 때 FNM과 현재 디렉터리의
Node 버전을 활성화합니다. 스크래치 셸은 기존 NVM
로더를 그대로 유지합니다. Conda도 두 셸에서 첫 `conda` 명령이 현재 셸에 훅을
로드합니다. 런타임 버전과 전역 패키지는 각 머신에 로컬로 유지하며, 프로필과
로더 원본은 `home/.config/zsh`에서 관리하고 Home Manager가 링크합니다.
일반 셸과 스크래치 셸은 OMP 상태 표시줄의 구성을 본뜬 공통 Starship
프롬프트를 사용해 호스트, 현재 디렉터리, Git 상태와 명령 실행 시간을 표시합니다.

## Zsh 명령 기록 검색

일반 Zsh와 scratch shell에서 `Ctrl+R`을 누르면 FZF가 shell history를
fuzzy-search하는 selector를 엽니다. 검색 결과를 선택하면 command line에
삽입되며 바로 실행되지 않으므로 검토하거나 수정한 뒤 Enter를 누릅니다. 일반
Zsh는 첫 prompt가 표시된 뒤 다른 UI helper와 함께 widget을 lazy-load합니다.
Scratch shell은 시작 성능을 유지하기 위해 첫 `Ctrl+R` 입력 시에만 widget을
load합니다. 두 shell 모두 `Ctrl+T`와 `Alt+C`는 FZF에 할당하지 않습니다.

## Zsh 시작 성능 유지

일반 셸의 eager/lazy 경계, 스크래치 셸과의 벤치마크 방법, 새 SDK나
completion을 추가할 때의 판단 기준, 검증 및 롤백 절차는
[`ZSH_PERFORMANCE.md`](../ZSH_PERFORMANCE.md)를 참고하세요. 각 Mac에서
dotfiles 작업을 위임받은 에이전트는 Zsh 변경 전에 이 문서를 읽어야 합니다.
