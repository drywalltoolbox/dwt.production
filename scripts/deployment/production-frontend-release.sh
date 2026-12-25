#!/usr/bin/env bash
# Controlled production React storefront release operations.
# SiteGround WordPress and unrelated public_html content are never mirrored or deleted.
set -euo pipefail
umask 077

action="${1:?action required}"
target="${2:?absolute public_html path required}"
private="${3:?absolute private release path required}"
release="${4:?40-character source commit required}"

[[ "$release" =~ ^[a-f0-9]{40}$ ]] || { echo "Invalid release identity" >&2; exit 2; }
[[ "$target" = /* && "$private" = /* ]] || { echo "Absolute paths required" >&2; exit 2; }
[[ -d "$target" && ! -L "$target" ]] || { echo "Existing, non-symlinked public_html required" >&2; exit 2; }
target="$(cd "$target" && pwd -P)"
[[ "${target##*/}" == "public_html" ]] || { echo "Target must be a public_html directory" >&2; exit 2; }
case "$private/" in
  "$target/"*) echo "Private release data must remain outside public_html" >&2; exit 2 ;;
esac
mkdir -p "$private"
[[ ! -L "$private" ]] || { echo "Symlinked private release root forbidden" >&2; exit 2; }
private="$(cd "$private" && pwd -P)"
case "$private/" in
  "$target/"*) echo "Private release data must remain outside public_html" >&2; exit 2 ;;
esac

incoming_root="$private/incoming"
snapshots="$private/snapshots"
release_records="$private/releases"
state="$private/current-release"
lock="$private/.production-frontend-release-lock"
mkdir -p "$incoming_root" "$snapshots" "$release_records"
[[ ! -L "$incoming_root" && ! -L "$snapshots" && ! -L "$release_records" ]] ||
  { echo "Release data directories must not be symlinks" >&2; exit 2; }

incoming="$incoming_root/$release"
snapshot="$snapshots/$release"
record="$release_records/$release"

is_release_file() {
  [[ "$1" =~ ^catalogues/(columbia|tapetech)/page-[0-9]{2,3}\.jpg$ ]] && return 0
  case "$1" in
    .htaccess|index.html|private-index.html|asset-manifest.json|storefront-public-routes.json|robots.txt|llms.txt|site.webmanifest|404.html|favicon.ico|favicon.png|favicon-16x16.png|favicon-32x32.png|favicon-48x48.png|apple-touch-icon.png|android-chrome-192x192.png|android-chrome-512x512.png|android-chrome-maskable-192x192.png|android-chrome-maskable-512x512.png) return 0 ;;
    assets/css/*|assets/fonts/*|assets/images/*|assets/js/*|errors/[0-9][0-9][0-9].html|errors/error.css|errors/error-page.js|errors/dtb-logo-black.webp|brands/*/schematic_data*.json) return 0 ;;
    *) return 1 ;;
  esac
}

collect_current_managed_files() {
  local path
  for path in .htaccess index.html private-index.html asset-manifest.json storefront-public-routes.json robots.txt llms.txt site.webmanifest 404.html \
    favicon.ico favicon.png favicon-16x16.png favicon-32x32.png favicon-48x48.png \
    apple-touch-icon.png android-chrome-192x192.png android-chrome-512x512.png \
    android-chrome-maskable-192x192.png android-chrome-maskable-512x512.png; do
    [[ ! -f "$target/$path" ]] || printf '%s\n' "$path"
  done
  for path in assets/css assets/fonts assets/images assets/js errors catalogues; do
    [[ ! -d "$target/$path" ]] || find "$target/$path" -type f -printf '%P\n' | sed "s#^#$path/#"
  done
  if [[ -d "$target/brands" ]]; then
    find "$target/brands" -type f -name 'schematic_data*.json' \
      ! -name 'schematic_data.schema.json' ! -name 'schematic_data_template.json' \
      -printf '%P\n' | sed 's#^#brands/#'
  fi
}

write_atomically() {
  local source="$1" relative="$2" destination temporary
  destination="$target/$relative"
  ensure_public_parent_directory "$relative"
  temporary="$(dirname "$destination")/.dtb-next-$(basename "$destination")-$release"
  install -m 644 "$source" "$temporary"
  mv -f "$temporary" "$destination"
}

ensure_public_parent_directory() {
  local relative="$1" parent="$target" component directory
  directory="${relative%/*}"
  [[ "$directory" != "$relative" ]] || return 0

  local -a components=()
  IFS='/' read -r -a components <<< "$directory"
  for component in "${components[@]}"; do
    [[ -n "$component" && "$component" != "." && "$component" != ".." ]] || {
      echo "Invalid public release directory: $relative" >&2
      return 1
    }
    parent="$parent/$component"
    [[ ! -L "$parent" ]] || {
      echo "Symlinked public release directory is forbidden: $parent" >&2
      return 1
    }
    if [[ -e "$parent" && ! -d "$parent" ]]; then
      echo "Public release parent is not a directory: $parent" >&2
      return 1
    fi
    if [[ ! -d "$parent" ]]; then
      mkdir "$parent"
    fi
    # Public files need traversable directories even though private release
    # staging intentionally runs under umask 077.
    chmod 755 "$parent"
  done
}

assert_public_release_permissions() {
  local relative="$1" parent="$target" component directory mode
  directory="${relative%/*}"
  if [[ "$directory" != "$relative" ]]; then
    local -a components=()
    IFS='/' read -r -a components <<< "$directory"
    for component in "${components[@]}"; do
      parent="$parent/$component"
      [[ -d "$parent" && ! -L "$parent" ]] || {
        echo "Missing or unsafe public release directory: $parent" >&2
        return 1
      }
      mode="$(stat -c '%a' "$parent")"
      [[ "$mode" == "755" ]] || {
        echo "Public release directory must be mode 755: $parent (found $mode)" >&2
        return 1
      }
    done
  fi

  [[ -f "$target/$relative" && ! -L "$target/$relative" ]] || {
    echo "Missing or unsafe public release file: $relative" >&2
    return 1
  }
  mode="$(stat -c '%a' "$target/$relative")"
  [[ "$mode" == "644" ]] || {
    echo "Public release file must be mode 644: $relative (found $mode)" >&2
    return 1
  }
}

restore_snapshot() {
  local prior_file current_file prior_release
  local previous_list="$snapshot/previous-files.txt"
  local release_list="$record/files.txt"
  [[ -d "$snapshot/files" && -f "$previous_list" && -f "$release_list" ]] || {
    echo "No complete production frontend snapshot for $release" >&2
    return 1
  }
  prior_release="$(cat "$snapshot/previous-release.txt")"
  # Switch to the prior routing contract first. Its referenced assets are still
  # present until the prior shell is restored and introduced files are removed.
  if grep -Fqx '.htaccess' "$previous_list"; then
    write_atomically "$snapshot/files/.htaccess" .htaccess
  fi
  while IFS= read -r prior_file; do
    [[ -n "$prior_file" && "$prior_file" != index.html && "$prior_file" != .htaccess ]] || continue
    write_atomically "$snapshot/files/$prior_file" "$prior_file"
  done < "$previous_list"
  [[ -f "$snapshot/files/index.html" ]] || { echo "Snapshot has no previous index.html" >&2; return 1; }
  write_atomically "$snapshot/files/index.html" index.html
  # The old shell is active before removing content-addressed assets and route
  # data that only the newer release referenced.
  while IFS= read -r current_file; do
    [[ -n "$current_file" ]] || continue
    if ! grep -Fqx -- "$current_file" "$previous_list"; then
      rm -f -- "$target/$current_file"
    fi
  done < "$release_list"
  printf '%s\n' "$prior_release" > "$private/.next-current-release"
  mv -f "$private/.next-current-release" "$state"
}

prune_old_snapshots() {
  local rank=0 candidate name
  while read -r _ candidate; do
    [[ -n "$candidate" ]] || continue
    name="${candidate##*/}"
    [[ "$name" =~ ^[a-f0-9]{40}$ && ! -L "$candidate" ]] || continue
    rank=$((rank + 1))
    if (( rank > 1 )); then
      rm -rf -- "$candidate"
      rm -rf -- "$release_records/$name"
    fi
  done < <(find "$snapshots" -mindepth 1 -maxdepth 1 -type d \
    -name '????????????????????????????????????????' -printf '%T@ %p\n' | sort -rn)
}

cleanup_stale_incoming() {
  local candidate name
  for candidate in "$incoming_root"/*; do
    [[ -e "$candidate" || -L "$candidate" ]] || continue
    name="${candidate##*/}"
    [[ "$name" =~ ^[a-f0-9]{40}$ && ! -L "$candidate" && -d "$candidate" ]] || continue
    if ! rm -rf -- "$candidate"; then
      echo "Warning: unable to remove stale incoming release: $name" >&2
    fi
  done
}

if [[ "$action" == "prepare" ]]; then
  if [[ -e "$incoming" ]]; then
    [[ -d "$incoming" && ! -L "$incoming" ]] || { echo "Existing incoming release is not a safe directory" >&2; exit 2; }
    echo "Reusing existing incoming release directory; publish will verify every file and checksum."
    exit 0
  fi
  mkdir -m 700 "$incoming"
  exit 0
fi

[[ "$action" == "publish" || "$action" == "rollback" || "$action" == "verify" ]] ||
  { echo "Unsupported production frontend action" >&2; exit 2; }
if [[ "$action" == "verify" ]]; then
  [[ -s "$record/sha256.txt" ]] || { echo "No release checksum record" >&2; exit 2; }
  (cd "$target" && sha256sum -c "$record/sha256.txt")
  while IFS= read -r path; do
    [[ -n "$path" ]] || continue
    assert_public_release_permissions "$path"
  done < "$record/files.txt"
  exit 0
fi

mkdir "$lock" 2>/dev/null || { echo "Production frontend lock held; inspect before clearing" >&2; exit 3; }
trap 'rmdir "$lock" 2>/dev/null || true' EXIT

current=""
[[ ! -f "$state" ]] || current="$(cat "$state")"
[[ -z "$current" || "$current" =~ ^[a-f0-9]{40}$ ]] || { echo "Invalid release state" >&2; exit 2; }

if [[ "$action" == "rollback" ]]; then
  [[ "$current" == "$release" ]] || { echo "Rollback refused: requested release is not current" >&2; exit 4; }
  restore_snapshot
  echo "Rolled back production storefront release: $release"
  exit 0
fi

[[ "$current" != "$release" ]] || { echo "Already published: $release"; exit 0; }
[[ -d "$incoming" && -s "$incoming/index.html" && -s "$incoming/private-index.html" && -s "$incoming/.htaccess" &&
   -s "$incoming/asset-manifest.json" && -s "$incoming/site.webmanifest" &&
   -s "$incoming/storefront-public-routes.json" && -s "$incoming/robots.txt" && -s "$incoming/llms.txt" && -s "$incoming/.dtb-file-sha256" ]] ||
  { echo "Incomplete production frontend payload" >&2; exit 2; }
[[ ! -e "$snapshot" && ! -e "$record" ]] || { echo "Release snapshot/record already exists; refusing ambiguous retry" >&2; exit 2; }
[[ ! -L "$incoming" ]] || { echo "Incoming release may not be a symlink" >&2; exit 2; }
if find "$incoming" -type l -print -quit | grep -q .; then
  echo "Symlinks are forbidden in production frontend payloads" >&2
  exit 2
fi
(cd "$incoming" && sha256sum -c .dtb-file-sha256 >/dev/null) ||
  { echo "Production frontend payload checksum failed" >&2; exit 2; }
grep -Fq 'RewriteRule ^$ index.html [L]' "$incoming/.htaccess" || { echo "Root homepage rewrite missing" >&2; exit 2; }
grep -Fq 'RewriteRule ^product/([^/]+)/?$ /products/$1 [R=301,L]' "$incoming/.htaccess" || { echo "Legacy product URL redirect missing" >&2; exit 2; }
grep -Fq 'RewriteRule ^products/([a-zA-Z0-9_-]+)/variations/([0-9]+)/?$ wp/index.php [QSA,L]' "$incoming/.htaccess" || { echo "Redirect-only variation alias route missing" >&2; exit 2; }
grep -Fq 'RewriteRule ^products/([a-zA-Z0-9_-]+)/$ /products/$1 [R=301,L,NE]' "$incoming/.htaccess" || { echo "Trailing-slash product redirect missing" >&2; exit 2; }
grep -Fq 'RewriteRule ^products/$ /products [R=301,L,NE]' "$incoming/.htaccess" || { echo "Products index trailing-slash redirect missing" >&2; exit 2; }
grep -Fq 'RewriteRule ^products/?$ wp/index.php?dtb_storefront=1 [QSA,L]' "$incoming/.htaccess" || { echo "Server-rendered products route missing" >&2; exit 2; }
grep -Fq 'RewriteRule ^products/([a-zA-Z0-9_-]+)$ wp/index.php [QSA,L]' "$incoming/.htaccess" || { echo "Canonical no-slash catalog product route missing" >&2; exit 2; }
grep -Fq 'RewriteRule ^(preview/technical-specifications|cart|settings/woocommerce|login|register|forgot-password|reset-password|dashboard)/?$ private-index.html [QSA,L]' "$incoming/.htaccess" || { echo "Private storefront route shell missing" >&2; exit 2; }
grep -Fq 'RewriteRule ^(repairs/(track|status/[^/]+)|returns/status/[^/]+|checkout/(complete|payment-failed|payment-cancelled)|order/[0-9]+|order-tracking/[^/]+|support/status/[^/]+|dashboard/repairs/[^/]+|error/[^/]+)/?$ private-index.html [QSA,L]' "$incoming/.htaccess" || { echo "Case-specific storefront route shell missing" >&2; exit 2; }
if grep -Eq '^[[:space:]]*RewriteRule \^ (index\.html|wp/index\.php) \[QSA,L\]' "$incoming/.htaccess"; then
  echo "Catch-all storefront route is forbidden" >&2
  exit 2
fi
if grep -Eq '^[[:space:]]*RewriteRule \^wc-stripe/v1' "$incoming/.htaccess"; then
  echo "Retired wc-stripe/v1 route is forbidden" >&2
  exit 2
fi
grep -Fq 'payment_intent=pi_' "$incoming/.htaccess" || { echo "WooPayments return routing missing" >&2; exit 2; }
grep -Fq 'Header always set Strict-Transport-Security "max-age=31536000"' "$incoming/.htaccess" || { echo "HSTS header missing" >&2; exit 2; }
if grep -Fq 'X-Robots-Tag "noindex, nofollow"' "$incoming/.htaccess"; then
  echo "Production payload is marked noindex" >&2
  exit 2
fi

mkdir -p -m 700 "$snapshot/files" "$record"
printf '%s\n' "$current" > "$snapshot/previous-release.txt"
collect_current_managed_files | sort -u > "$snapshot/previous-files.txt"
grep -Fqx '.htaccess' "$snapshot/previous-files.txt" &&
  grep -Fqx 'index.html' "$snapshot/previous-files.txt" || {
    echo "Existing root must contain .htaccess and index.html before release" >&2
    exit 2
  }
while IFS= read -r path; do
  [[ -n "$path" ]] || continue
  is_release_file "$path" || { echo "Unexpected preexisting managed path: $path" >&2; exit 2; }
  mkdir -p "$snapshot/files/$(dirname "$path")"
  cp -p -- "$target/$path" "$snapshot/files/$path"
done < "$snapshot/previous-files.txt"

find "$incoming" -type f ! -name .dtb-file-sha256 -printf '%P\n' | sort > "$record/files.txt"
while IFS= read -r path; do
  [[ -n "$path" ]] || continue
  is_release_file "$path" || { echo "Payload path outside production storefront allowlist: $path" >&2; exit 2; }
done < "$record/files.txt"
cp "$incoming/.dtb-file-sha256" "$record/sha256.txt"

recover_partial_publish() {
  echo "Publish failed; restoring previous production storefront files" >&2
  restore_snapshot || echo "Automatic restoration failed; use the Updraft full-site backup" >&2
}
trap 'recover_partial_publish; rmdir "$lock" 2>/dev/null || true' ERR

# Copy content-addressed assets and static error files first. No public_html
# directories are synchronized with --delete; WordPress and shared media survive.
while IFS= read -r path; do
  case "$path" in
    .htaccess|index.html|private-index.html|asset-manifest.json|robots.txt|site.webmanifest) continue ;;
  esac
  write_atomically "$incoming/$path" "$path"
done < "$record/files.txt"

# Update metadata after assets and the route manifest are present.
for path in site.webmanifest asset-manifest.json robots.txt; do
  write_atomically "$incoming/$path" "$path"
done

# Publish the shell after all resources it references. Activate new path routing
# last so each explicit rule always has its matching HTML shell and manifest.
write_atomically "$incoming/index.html" index.html
write_atomically "$incoming/private-index.html" private-index.html
write_atomically "$incoming/.htaccess" .htaccess
printf '%s\n' "$release" > "$private/.next-current-release"
mv -f "$private/.next-current-release" "$state"
trap 'rmdir "$lock" 2>/dev/null || true' ERR

prune_old_snapshots || echo "Warning: unable to prune older frontend snapshots" >&2
rm -rf -- "$incoming"
cleanup_stale_incoming
echo "Published production storefront release: $release"
