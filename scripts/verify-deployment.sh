#!/usr/bin/env bash
set -euo pipefail

expected=${1:?Pass the reviewed registries.json path}
expected_size=$(wc -c < "$expected" | tr -d '[:space:]')
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

for attempt in {1..12}; do
  # Never reuse response data from an earlier attempt.
  : > "$work/headers"
  : > "$work/body"
  curl_exit=0
  status=$(curl --disable --noproxy '*' --proto '=https' --max-time 8 \
    --connect-timeout 4 --max-filesize "$expected_size" \
    --header 'Accept-Encoding: identity' \
    --silent --show-error --dump-header "$work/headers" --output "$work/body" \
    --write-out '%{http_code}' https://registry.frillab.com/registries.json) || curl_exit=$?
  tr -d '\r' < "$work/headers" > "$work/normalized"

  if [[ "$curl_exit" != 0 ]]; then
    reason="curl exit $curl_exit"
  elif [[ "$status" != 200 ]]; then
    reason='unexpected HTTP status'
  elif ! grep -Fixq 'Content-Type: application/json; charset=utf-8' "$work/normalized"; then
    reason='unexpected Content-Type'
  elif ! grep -Fixq 'Cache-Control: public, max-age=60, must-revalidate' "$work/normalized"; then
    reason='unexpected Cache-Control'
  elif ! cmp -s "$expected" "$work/body"; then
    reason='response bytes differ from reviewed directory'
  else
    shasum -a 256 "$work/body"
    exit 0
  fi

  printf 'Verification attempt %s/12: %s (HTTP %s, expected %s bytes, received %s bytes)\n' \
    "$attempt" "$reason" "${status:-000}" "$expected_size" \
    "$(wc -c < "$work/body" | tr -d '[:space:]')" >&2
  # Report only relevant headers, not response bodies, cookies, or arbitrary headers.
  grep -Ei '^(HTTP/|Content-Type:|Content-Length:|Content-Encoding:|Cache-Control:|CF-Cache-Status:|CF-Mitigated:|CF-Ray:)' \
    "$work/normalized" >&2 || true
  if [[ "$attempt" -lt 12 ]]; then sleep 6; fi
done

echo 'Public directory did not serve the reviewed bytes and required headers.' >&2
exit 1
