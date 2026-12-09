#!/bin/bash
# Fixture test for the DRESS gate: a bare room must fail (a) and (b), a dressed one must pass, a close-up is skipped. Exit 1 on failure.
cd "$(dirname "$0")/.."
VIDEO=18_coffee npx tsx --tsconfig src/videos/18_coffee/tsconfig.json src/engine/check/fixtures/dress/dresstest.ts
