#!/bin/bash
set -e
SPEC_DIR="$(dirname "$0")/specs"
mkdir -p "$SPEC_DIR"

# GitHub REST API
echo "Downloading GitHub REST API spec..."
curl -sL "https://raw.githubusercontent.com/github/rest-api-description/main/descriptions/api.github.com/api.github.com.json" -o "$SPEC_DIR/github.json"

# GitLab API
echo "Downloading GitLab API spec..."
curl -sL "https://gitlab.com/gitlab-org/gitlab/-/raw/master/doc/api/openapi/openapi.yaml" -o "$SPEC_DIR/gitlab.yaml"

echo "Specs downloaded to $SPEC_DIR"
