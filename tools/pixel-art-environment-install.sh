#!/usr/bin/env bash
# Idempotent pixel-art toolchain for Bee Abusive Industry Cloud Agent VMs.
# Bake into the environment install script, or run once on a VM then snapshot THAT VM.
# Store docs: Project Agent Store docs/pixel-art-vm-tools.md, pixel-art-vm-install.md,
# pixel-art-mcp-dashboard.md (coordinator store).
set -euo pipefail

BASE="${PIXEL_ART_TOOLS_HOME:-/home/ubuntu/pixel-art-tools}"
LIBRESPRITE_VERSION="${LIBRESPRITE_VERSION:-v1.3}"
LIBRESPRITE_APPIMAGE_URL="${LIBRESPRITE_APPIMAGE_URL:-https://github.com/LibreSprite/LibreSprite/releases/download/${LIBRESPRITE_VERSION}/libresprite-v1.3-linux-x86_64.AppImage}"
PXCLI_REPO="${PXCLI_REPO:-https://github.com/vossenwout/pixel-art-cli.git}"
MCP_REPO="${MCP_REPO:-https://github.com/vchopDev/libresprite-mcp.git}"
PIXELFORGE_REPO="${PIXELFORGE_REPO:-https://github.com/ervareza/agent-skill-pixel-art.git}"
SPARKPIX_REPO="${SPARKPIX_REPO:-https://github.com/hoihky/spark-pix.git}"
SPRITE_FORGE_SKILL_URL="${SPRITE_FORGE_SKILL_URL:-https://raw.githubusercontent.com/aradotso/trending-skills/main/skills/agent-sprite-forge/SKILL.md}"

mkdir -p "$BASE"/{bin,src,skills,logs}
export DEBIAN_FRONTEND=noninteractive
export PATH="$BASE/bin:${HOME}/.local/bin:${HOME}/go/bin:${PATH:-/usr/bin:/bin}"
export GOPATH="${GOPATH:-$HOME/go}"
export GOTOOLCHAIN="${GOTOOLCHAIN:-auto}"

log() { printf '[pixel-art-install] %s\n' "$*" | tee -a "$BASE/logs/install.log"; }

# --- apt (includes golang-go so pxcli builds on fresh boots without a preinstalled Go) ---
log "apt: pngcheck imagemagick fuse/libfuse2 golang-go"
if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update -qq
  sudo apt-get install -y -qq \
    -o Dpkg::Options::="--force-confdef" \
    -o Dpkg::Options::="--force-confold" \
    pngcheck imagemagick fuse libfuse2t64 ca-certificates curl git golang-go \
    || sudo apt-get install -y -qq \
      -o Dpkg::Options::="--force-confdef" \
      -o Dpkg::Options::="--force-confold" \
      pngcheck imagemagick fuse libfuse2 ca-certificates curl git golang-go
fi

# Refresh PATH in case apt just installed go
hash -r 2>/dev/null || true
export PATH="$BASE/bin:${HOME}/.local/bin:${HOME}/go/bin:/usr/lib/go/bin:${PATH:-/usr/bin:/bin}"

# --- pip ---
log "pip: Pillow uppercut-pixel-art-sheets"
python3 -m pip install --user -U pip >/dev/null
python3 -m pip install --user -U Pillow uppercut-pixel-art-sheets

# --- pxcli (headless) ---
log "pxcli: clone/build"
if [[ ! -d $BASE/src/pixel-art-cli/.git ]]; then
  rm -rf "$BASE/src/pixel-art-cli"
  git clone --depth 1 "$PXCLI_REPO" "$BASE/src/pixel-art-cli"
else
  git -C "$BASE/src/pixel-art-cli" fetch --depth 1 origin
  git -C "$BASE/src/pixel-art-cli" reset --hard FETCH_HEAD
fi
if ! command -v go >/dev/null 2>&1; then
  log "ERROR: go still not found after golang-go apt install"
  exit 1
fi
( cd "$BASE/src/pixel-art-cli" && go build -o "$BASE/bin/pxcli" ./cmd/pxcli )
mkdir -p "$HOME/.local/bin"
ln -sfn "$BASE/bin/pxcli" "$HOME/.local/bin/pxcli"

# --- LibreSprite AppImage → extract ---
log "LibreSprite: AppImage ${LIBRESPRITE_VERSION}"
# normalize filename used historically
APPIMG_ALIAS="$BASE/src/libresprite-v1.3-linux-x86_64.AppImage"
if [[ ! -f $APPIMG_ALIAS ]]; then
  curl -fL --retry 3 -o "$APPIMG_ALIAS" "$LIBRESPRITE_APPIMAGE_URL"
fi
chmod +x "$APPIMG_ALIAS"
if [[ ! -x $BASE/src/squashfs-root/bin/libresprite ]]; then
  rm -rf "$BASE/src/squashfs-root"
  ( cd "$BASE/src" && ./libresprite-v1.3-linux-x86_64.AppImage --appimage-extract )
fi
ln -sfn "$BASE/src/squashfs-root/bin/libresprite" "$BASE/bin/libresprite"
ln -sfn "$BASE/bin/libresprite" "$HOME/.local/bin/libresprite"

# --- libresprite-mcp ---
log "libresprite-mcp: clone/install"
if [[ ! -d $BASE/src/libresprite-mcp/.git ]]; then
  rm -rf "$BASE/src/libresprite-mcp"
  git clone --depth 1 "$MCP_REPO" "$BASE/src/libresprite-mcp"
else
  git -C "$BASE/src/libresprite-mcp" fetch --depth 1 origin
  git -C "$BASE/src/libresprite-mcp" reset --hard FETCH_HEAD
fi
python3 -m pip install --user -e "$BASE/src/libresprite-mcp"
ln -sfn "$HOME/.local/bin/libresprite-mcp" "$BASE/bin/libresprite-mcp"

# --- skills ---
log "skills: PixelForge spark-pix agent-sprite-forge chroma-key-hard"
if [[ ! -d $BASE/skills/agent-skill-pixel-art/.git ]]; then
  rm -rf "$BASE/skills/agent-skill-pixel-art"
  git clone --depth 1 "$PIXELFORGE_REPO" "$BASE/skills/agent-skill-pixel-art"
fi
if [[ ! -d $BASE/skills/spark-pix/.git ]]; then
  rm -rf "$BASE/skills/spark-pix"
  git clone --depth 1 "$SPARKPIX_REPO" "$BASE/skills/spark-pix"
fi
mkdir -p "$BASE/skills/agent-sprite-forge"
curl -fsSL -o "$BASE/skills/agent-sprite-forge/SKILL.md" "$SPRITE_FORGE_SKILL_URL"

mkdir -p "$BASE/skills/chroma-key-hard"
cat > "$BASE/skills/chroma-key-hard/SKILL.md" <<'EOF'
---
name: chroma-key-hard
description: Hard chroma-key a PNG (#FF00FF or #00FF00) to RGBA transparency for pixel art.
---
Run: python3 /home/ubuntu/pixel-art-tools/skills/chroma-key-hard/chroma_key.py INPUT.png OUTPUT.png [--key FF00FF]
EOF
cat > "$BASE/skills/chroma-key-hard/chroma_key.py" <<'PY'
#!/usr/bin/env python3
import argparse
from PIL import Image

def main():
    p = argparse.ArgumentParser()
    p.add_argument("src"); p.add_argument("dst")
    p.add_argument("--key", default="FF00FF")
    args = p.parse_args()
    key = args.key.lstrip("#")
    kr, kg, kb = int(key[0:2], 16), int(key[2:4], 16), int(key[4:6], 16)
    im = Image.open(args.src).convert("RGBA")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if (r, g, b) == (kr, kg, kb):
                px[x, y] = (r, g, b, 0)
    im.save(args.dst)
    print(f"wrote {args.dst} ({w}x{h}) key=#{key}")

if __name__ == "__main__":
    main()
PY
chmod +x "$BASE/skills/chroma-key-hard/chroma_key.py"

# --- env.sh + bashrc ---
cat > "$BASE/env.sh" <<EOF
# Source: source $BASE/env.sh
export PIXEL_ART_TOOLS_HOME=$BASE
export PATH="\$PIXEL_ART_TOOLS_HOME/bin:\$HOME/.local/bin:\$PATH"
export LIBRESPRITE_BIN="\$PIXEL_ART_TOOLS_HOME/bin/libresprite"
export PIXEL_ART_SKILLS="\$PIXEL_ART_TOOLS_HOME/skills"
EOF

if [[ -f $HOME/.bashrc ]] && ! grep -q 'pixel-art-tools/env.sh' "$HOME/.bashrc" 2>/dev/null; then
  printf '\n# Pixel art toolchain (BAI remote)\n[ -f "%s/env.sh" ] && . "%s/env.sh"\n' "$BASE" "$BASE" >> "$HOME/.bashrc"
fi

# --- verify ---
export LIBRESPRITE_BIN="$BASE/bin/libresprite"
python3 - <<'PY'
import PIL, uppercut_pixel_art_sheets  # noqa: F401
from importlib.metadata import version
print("Pillow", PIL.__version__)
print("uppercut", version("uppercut-pixel-art-sheets"))
print("libresprite-mcp", version("libresprite-mcp"))
PY
command -v pngcheck identify pxcli libresprite libresprite-mcp >/dev/null
"$BASE/bin/libresprite" --version | head -1
"$BASE/bin/pxcli" --help >/dev/null
test -f "$BASE/skills/agent-skill-pixel-art/skills/pixel-art/SKILL.md"
test -f "$BASE/skills/spark-pix/SKILL.md"
test -f "$BASE/skills/agent-sprite-forge/SKILL.md"

{
  echo "date: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "BASE=$BASE"
  echo "LIBRESPRITE_BIN=$LIBRESPRITE_BIN"
  which pngcheck identify pxcli libresprite libresprite-mcp go
  go version || true
} | tee "$BASE/logs/versions.txt"

log "OK — source $BASE/env.sh ; MCP: see Project store pixel-art-mcp-dashboard.md"
