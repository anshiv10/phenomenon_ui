"""Add the Olive standard palette to sites installed before v0.8.0.

A fresh install seeds every standard palette. An existing site only has the
ones that shipped when it was installed, because install.sync_standard_palettes
never creates a missing row on migrate (it may be one the site deleted). This
runs once, so the palette appears in the dropdown and a later deletion stands.

It adds a record and nothing else: Settings, user assignments and Custom CSS
are not touched, so no desk changes colour because of it.
"""

from phenomenon_ui.install import add_standard_palette


def execute():
	add_standard_palette("Olive")
