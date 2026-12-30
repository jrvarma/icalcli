# 1.1.9 released 2026-12-30
Version bump and bugfix

# 1.1.9 released 2026-12-30
Version bump

# 1.1.8a released 2026-12-30
Bugfix

# 1.1.8 released 2026-12-30

* Fixed #16 file sync silently removes tasks, journal entries and calendar properties
* Enforced icalendar >= 7.0.0 to avoid supporting old version
* Fixed some bugs in etebase backend

# 1.1.7 released 2026-12-29
Allowed file backend to be used with a non existent ICS file.

Fixed some bugs in etebase backend

# 1.1.6 released 2026-09-10
Fixed a version mismatch in __init__.py

# 1.1.5 released 2026-07-27
Fixed a bug in 1.1.4

# 1.1.4 released 2026-07-22
The `iCalendar` package made a breaking change in version 7. Fixes in 1.1.4 ensure compatibility with both old and new versions of `iCalendar` package. 
Also replaced `setup.py` with `pyproject.toml`.

# 1.1.3 released 2024-12-18
Bug fixes 

# 1.1 released 2024-10-18 and
# 1.1.2 released 2024-10-21
Added backend for EteSync 2.0 (etebase). 

# 1.0.6 released 2024-05-03
Bug fixes

# 1.0.5 released 2024-04-17

* Added `cal5w` command to provide current week, two past weeks and two future weeks in a calendar format. 
* Introduced option to get more event details (end time, alarm, location, free/busy) in week and calendar views.
* Extended the file backend to allow multiple `ics` files in read only mode.

# 1.0.4 released 2022-10-11
Bug fixes

# 1.0.3 released 2022-09-19
Bug fixes

# 1.0.2 released 2022-08-17
Bug fixes

# 1.0.1 released 2022-08-16
Bug fixes

# 1.0.0 released 2022-08-16

## Added

* Added support for recurring events using [python-recurring-ical-events ](https://github.com/niccokunzmann/python-recurring-ical-events). 
* It is also possible to create and edit recurring events The recurrence rule has to be given as a string using the `--rrule` option to the `add` and `edit` commands (for example `--rrule FREQ=DAILY;COUNT=5`). Editing/deleting modifies/deletes all occurrences of the event. To delete a single occurrence, use `--exdate`.
* Added support for creating/editing events using raw ICS text. This is mainly for properties (like `attendee` and `comment`) that are not available as command line options.
* If duplicate UIDs are found, they are de-duplicated and the calendar is opened in read only mode. Editing a file with multiple UIDs is dangerous.

## Changed

* Searching for events without any start or end parameters now returns event occurrences only within the last 5 years and next 5 years (this number can be changed with the option `--default_past_years` and `--default_future_years`). More events can be obtained using explicit start and end parameters. For example, `s home '-10 y' 15y` will go back 10 years and forward 15 years. This change was necessitated because a single recurring event (without any `COUNT` or `UNTIL` restrictions) can generate an infinite number of occurrences.
* The `-u` or `--uid` option has been removed and replaced by a more general `-p` or `--property` option that allows any property of the event to be searched. For example, `s -p rrule DAILY` will display all events with a recurrence rule that has a daily frequency.
* Many Bug fixes.
* Several method names were changed (the leading underscore was dropped from all method names), but these were intended to be used only internally. 

# 0.9.9 released 2022-07-12

## Added

* Check for errors while parsing `iCalendar` events
* Added option to provide stack trace for errors. By default, most errors are caught using try blocks and only a cryptic summary is provided. With this option, the stack trace is printed, but the program continues to run.

## Changed

* A few bug fixes

