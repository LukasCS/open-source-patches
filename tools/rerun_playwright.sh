#!/bin/bash
# Re-runs the Playwright checks for the four patches and writes the logs into runs/.
# For each patch: apply it to the base commit, put the one source file back to the base version and run the new test
# (it must fail), then restore the source file and run the whole spec file (it must pass).
# Browser tests run inside the official Playwright image, because it carries a matching Chromium.
#
# Usage: tools/rerun_playwright.sh /path/to/playwright-clone
# The clone needs the base commit, `npm ci` done once (PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 is enough) and Docker running.
set -u
PW=$(cd "${1:?path to a playwright clone}" && pwd)
HERE=$(cd "$(dirname "$0")/.." && pwd)
OUT=${OUT:-$HERE/runs}
BASE=780888d4ffb6a553fc81089ef3aaa36639bfc176
IMAGE=mcr.microsoft.com/playwright:v1.66.0-noble
DOCKER="docker run --rm --ipc=host -v $PW:/work -w /work -e CI=1 $IMAGE"
SUMMARY=$OUT/rerun-summary.txt
: > "$SUMMARY"
cd "$PW"

prepare () { # patch-dir
  git checkout -q --force --detach $BASE && git clean -qfd tests packages
  git apply "$HERE/patches/$1"/0001-*.patch
}
run_case () { # patch-dir source-file kind spec grep
  local dir=$1 src=$2 kind=$3 spec=$4 grep=$5
  prepare $dir
  git show $BASE:$src > $src
  npm run build >/dev/null 2>&1
  if [ $kind = runner ]; then
    npm run ttest -- $spec -g "$grep" > "$OUT/$dir-before-fix.log" 2>&1
  else
    $DOCKER npx playwright test --config=tests/library/playwright.config.ts --project=chromium-page $spec -g "$grep" > "$OUT/$dir-before-fix.log" 2>&1
  fi
  echo "$dir before: exit $?" | tee -a "$SUMMARY"
  git checkout -q -- $src && prepare $dir
  npm run build >/dev/null 2>&1
  if [ $kind = runner ]; then
    npm run ttest -- $spec > "$OUT/$dir-with-fix.log" 2>&1
  else
    $DOCKER npx playwright test --config=tests/library/playwright.config.ts --project=chromium-page $spec > "$OUT/$dir-with-fix.log" 2>&1
  fi
  echo "$dir with fix: exit $?" | tee -a "$SUMMARY"
  npx eslint $(git diff --name-only | grep '\.ts$') > "$OUT/$dir-eslint.log" 2>&1
  echo "eslint fix-${dir#playwright-}: exit $?" | tee -a "$SUMMARY"
}
run_case playwright-44799 packages/playwright/src/transform/transform.ts runner tests/playwright-test/resolver.spec.ts ".mts and .cts"
run_case playwright-44794 packages/playwright/src/transform/transform.ts runner tests/playwright-test/resolver.spec.ts "exact path key"
run_case playwright-44800 packages/injected/src/injectedScript.ts page tests/page/expect-misc.spec.ts "EX-33[12]"
npm run test -- --list --reporter=./tests/config/registryReporter.ts > "$OUT/playwright-44800-registry.log" 2>&1
echo "registry 44800: exit $?" | tee -a "$SUMMARY"
run_case playwright-44797 packages/injected/src/ariaSnapshot.ts page tests/page/to-match-aria-snapshot.spec.ts "AR-178"
npm run test -- --list --reporter=./tests/config/registryReporter.ts > "$OUT/playwright-44797-registry.log" 2>&1
echo "registry 44797: exit $?" | tee -a "$SUMMARY"
# Firefox: recorded to show why it does not start with this image
$DOCKER npx playwright test --config=tests/library/playwright.config.ts --project=firefox-page tests/page/to-match-aria-snapshot.spec.ts -g "AR-178" > "$OUT/playwright-44797-firefox-attempt.log" 2>&1
echo "firefox: exit $?" | tee -a "$SUMMARY"
echo "node $(node --version) host; $($DOCKER node --version) in image" > "$OUT/versions.txt"
git checkout -q --force --detach $BASE && git clean -qfd tests packages
