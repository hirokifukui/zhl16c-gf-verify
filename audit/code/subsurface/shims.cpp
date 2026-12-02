// SPDX-License-Identifier: GPL-2.0-only
// Copyright (c) 2026 Hiroki Fukui. get_gas_string below is copied from Subsurface core/qthelper.cpp (the Subsurface developers, GPL-2.0).
// Link shims for Subsurface infrastructure that the planner core references
// transitively but that is unrelated to decompression planning.
//  - "UNUSED" stubs abort() if ever called, proving they are not on the planning path.
//  - "COPY"   stubs are verbatim copies of the upstream implementation (core/qthelper.cpp).
//  - "FIXED"  stubs return a constant (only used for cosmetic text in the planner notes).
#include "core/dive.h"
#include "core/divecomputer.h"
#include "core/units.h"
#include "core/selection.h"
#include "core/version.h"
#include "core/git-access.h"
#include "core/qthelper.h"
#include <QString>
#include <QDateTime>
#include <cstdio>
#include <cstdlib>

[[noreturn]] static void unused(const char *what)
{
	fprintf(stderr, "shim: unexpected call to %s\n", what);
	abort();
}

// COPY (core/qthelper.cpp)
QString get_gas_string(struct gasmix gas)
{
	return QString::fromStdString(gas.name());
}

// FIXED: planner notes header only
std::string get_current_date() { return "(date)"; }
const char *subsurface_canonical_version() { return "22804ae12bb0"; }

// errorhelper / UI notification: print instead of showing a dialog
void uiNotification(const QString &msg) { fprintf(stderr, "uiNotification: %s\n", msg.toUtf8().constData()); }

// UNUSED: selection (core/selection.cpp needs the Qt-model notifier)
int amount_selected = 0;
struct dive *current_dive = nullptr;
void select_newest_visible_dive() { unused("select_newest_visible_dive"); }
void select_single_dive(struct dive *) { unused("select_single_dive"); }
std::vector<dive *> getDiveSelection() { unused("getDiveSelection"); }

// UNUSED: qthelper / git / xml / version
QDateTime timestampToDateTime(timestamp_t) { unused("timestampToDateTime"); }
timestamp_t dateTimeToTimestamp(const QDateTime &) { unused("dateTimeToTimestamp"); }
QString get_short_dive_date_string(timestamp_t) { unused("get_short_dive_date_string"); }
void emit_reset_signal() { unused("emit_reset_signal"); }
void parse_location(const char *, location_t *) { unused("parse_location"); }
uint32_t calculate_string_hash(const char *) { unused("calculate_string_hash"); }
void clear_git_id() { unused("clear_git_id"); }
void clear_min_datafile_version() { unused("clear_min_datafile_version"); }
void save_one_dive_to_mb(struct membuffer *, const struct dive &, bool) { unused("save_one_dive_to_mb"); }
