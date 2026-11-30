#!/bin/sh
# Entry point for this static site only. Keep the previous complete bundle as fallback.
set -eu
mescla_stage=/site/staging
mescla_archive=/site/site.tar.gz.new
mescla_manifest=/site/files.new
mescla_valid=0
mescla_ref="${MESCLA_SITE_REF:-main}"
# Exact allowlist, also checked against scripts/public_bundle.py.
mescla_expected="index.html privacidade/index.html prisma/index.html para/empreendedores/index.html para/creators/index.html para/consultorias/index.html para/agencias/index.html para/advocacia/index.html assets/mescla-logo.svg assets/mescla-favicon.svg assets/home.css assets/fiandeiros.js assets/home.js assets/segments.css assets/measurement.js assets/measurement-config.js assets/experience.css assets/experience.js assets/infographics.js assets/infographics.js.LEGAL.txt assets/infographics-LICENSE.txt assets/icons/lucide/LICENSE.txt en/index.html zh/index.html en/for/entrepreneurs/index.html en/for/creators/index.html en/for/consultancies/index.html en/for/agencies/index.html en/for/law-firms/index.html zh/for/entrepreneurs/index.html zh/for/creators/index.html zh/for/consultancies/index.html zh/for/agencies/index.html zh/for/law-firms/index.html en/privacy/index.html zh/privacy/index.html assets/locale.css assets/home-en.js assets/home-zh.js assets/fiandeiros-en.js assets/fiandeiros-zh.js assets/experience-en.js assets/experience-zh.js assets/infographics-en.js assets/infographics-zh.js assets/infographics-en.js.LEGAL.txt assets/infographics-zh.js.LEGAL.txt assets/fonts/fonts.css assets/fonts/fraunces-OFL.txt assets/fonts/fraunces-latin-ext-italic.woff2 assets/fonts/fraunces-latin-ext-normal.woff2 assets/fonts/fraunces-latin-italic.woff2 assets/fonts/fraunces-latin-normal.woff2 assets/fonts/instrument-sans-OFL.txt assets/fonts/instrument-sans-latin-ext-normal.woff2 assets/fonts/instrument-sans-latin-normal.woff2 assets/fonts/jetbrains-mono-OFL.txt assets/fonts/jetbrains-mono-latin-ext-normal.woff2 assets/fonts/jetbrains-mono-latin-normal.woff2 assets/fonts/plus-jakarta-sans-OFL.txt assets/fonts/plus-jakarta-sans-latin-ext-normal.woff2 assets/fonts/plus-jakarta-sans-latin-normal.woff2"
if wget -q --timeout=30 -O "$mescla_archive" "https://raw.githubusercontent.com/neoari/mescla-lp/$mescla_ref/site.tar.gz"; then
  if tar -tzf "$mescla_archive" > "$mescla_manifest"; then
    mescla_valid=1
    while IFS= read -r mescla_file; do
      case " $mescla_expected " in
        *" $mescla_file "*) ;;
        *) mescla_valid=0 ;;
      esac
    done < "$mescla_manifest"
  fi
fi
if [ "$mescla_valid" = 1 ]; then
  rm -rf "$mescla_stage"
  mkdir -p "$mescla_stage"
  if tar -xzf "$mescla_archive" -C "$mescla_stage"; then
    for mescla_file in $mescla_expected; do
      if [ ! -s "$mescla_stage/$mescla_file" ]; then mescla_valid=0; fi
    done
  else
    mescla_valid=0
  fi
fi
if [ "$mescla_valid" = 1 ]; then
  rm -rf /site/previous
  if [ -d /site/active ]; then mv /site/active /site/previous; fi
  mv "$mescla_stage" /site/active
  mv "$mescla_archive" /site/site.tar.gz
else
  echo 'Mescla: bundle download or validation failed; using cached site.' >&2
fi
rm -f "$mescla_archive" "$mescla_manifest"
# Compatibility with the older single-page deployment on the first migration.
if [ ! -s /site/active/index.html ] && [ -s /site/index.html ]; then
  mkdir -p /site/active
  cp /site/index.html /site/active/index.html
fi
test -s /site/active/index.html
cp -R /site/active/. /usr/share/nginx/html/
exec nginx -g 'daemon off;'
