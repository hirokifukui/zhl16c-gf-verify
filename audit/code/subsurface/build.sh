#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
# Copyright (c) 2026 Hiroki Fukui.
# Build the headless Subsurface planner driver.
# Prereqs (Ubuntu 24.04): g++ (C++20), pkg-config, qtbase5-dev, libxml2-dev, libxslt1-dev, libgit2-dev
#   (only headers of libxml2/libxslt/libgit2 are needed; nothing links against them).
# Sources: src/core = verbatim copy of core/ from Subsurface 22804ae12bb0789043c19654757fac32bee16cd0
#          third_party/libdc = Subsurface/libdc at dbf9fc7e512d (the pinned submodule), headers only
#          shim/libdivecomputer/version.h = generated from libdc's version.h.in
set -euo pipefail
cd "$(dirname "$0")"
HERE=$(pwd)
if [ ! -d src/core ]; then
	mkdir -p src && cp -r "${SS_CORE:?set SS_CORE to subsurface/core at 22804ae}" src/core
fi
if [ ! -d third_party/libdc/include ]; then
	mkdir -p third_party && git init -q third_party/libdc
	git -C third_party/libdc remote add origin https://github.com/Subsurface/libdc.git
	git -C third_party/libdc fetch -q --depth 1 origin dbf9fc7e512dbba981a613bd277c12b40ad4ae48
	git -C third_party/libdc checkout -q FETCH_HEAD
fi
mkdir -p shim/libdivecomputer build
sed -e 's/@DC_VERSION@/0.9.0-shim/; s/@DC_VERSION_MAJOR@/0/; s/@DC_VERSION_MINOR@/9/; s/@DC_VERSION_MICRO@/0/' \
	third_party/libdc/include/libdivecomputer/version.h.in > shim/libdivecomputer/version.h

CXXFLAGS="-std=c++20 -O2 -fPIC $(pkg-config --cflags Qt5Core Qt5Gui libxml-2.0 libxslt libgit2)"
INC="-Ishim -Ithird_party/libdc/include -Isrc/core -Isrc"
CORE="deco planner dive divecomputer gas gas-model event sample pref units divelist divelog equipment
      errorhelper subsurface-string eventtype plannernotes trip triptable divesite taxonomy tag membuffer
      string-format time device sha1 format po2 gettextfromc filterconstraint fulltext"
OBJS=""
for f in $CORE; do
	g++ $CXXFLAGS $INC -c src/core/$f.cpp -o build/$f.o &
	OBJS="$OBJS build/$f.o"
done
g++ $CXXFLAGS $INC -c driver.cpp -o build/driver.o &
g++ $CXXFLAGS $INC -c shims.cpp -o build/shims.o &
wait
g++ -o ss_drv build/driver.o build/shims.o $OBJS $(pkg-config --libs Qt5Core Qt5Gui)
echo "built $HERE/ss_drv"
