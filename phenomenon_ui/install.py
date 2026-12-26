"""Standard palettes.

Shipped as records rather than as a hard-coded Select, so "create your own"
needs no code: a palette is a row, the Settings form links to it, and a new one
appears in the dropdown the moment it is saved.

Seeded on install and re-asserted on every migrate. Standard rows are kept in
step with the app; anything a site creates is never touched, and a standard row
that a site has deleted is not resurrected, because deleting it was a decision.
A palette added in a later release reaches existing sites through a patch
(patches.txt), which runs once, for the same reason.

Nothing here chooses a palette for a site. A new install starts on the
specification palette, and Settings is never written by this module.

Every function here is wrapped so that it cannot raise. A theme that fails to
seed is a cosmetic loss; a theme that fails an install or a migrate is an outage.
"""

import frappe

STANDARD_PALETTES = (
	# name, accent, chrome, canvas ("" keeps the specification canvas)
	("Phenomenon Default", "#0b5f68", "#1e2a35", ""),
	("Indigo", "#3b4cb8", "#1c2340", ""),
	("Forest", "#1f6b44", "#1b2a24", ""),
	("Plum", "#7a3b73", "#2a1f2e", ""),
	("Copper", "#9a4f1c", "#2b2119", ""),
	("Steel", "#2b6ca3", "#222d38", ""),
	("Graphite", "#4a5a6b", "#242a30", ""),
	("Light Chrome", "#0b5f68", "#eef1f3", ""),
	("Warm Paper", "#0b5f68", "#2b2119", "#fdf8ef"),
	# A TUNED palette. These three colours do not go through derivation: they
	# select a complete token set written by hand (tokens/_palette.scss, the
	# "OLIVE" section), matched in public/js/phenomenon/palette.js by exactly
	# these values. Change one here and it stops being the tuned set and
	# becomes an ordinary derived palette, so change all three places or none.
	("Olive", "#5b6b12", "#2b331a", "#fbf6ec"),
)


MANAGER_ROLE = "Phenomenon UI Manager"


def _log(title: str):
	"""Record a failure without becoming one.

	Every function below promises not to raise, and each keeps the promise by
	logging in its `except`. On a site broken badly enough, writing the Error
	Log can itself fail, and then the handler is the thing that breaks the
	install. A logger that can throw is not a safety net.
	"""
	try:
		frappe.log_error(title=title)
	except Exception:
		pass


def after_install():
	ensure_manager_role()
	sync_standard_palettes(create_missing=True)


def after_migrate():
	ensure_manager_role()
	sync_standard_palettes(create_missing=False)


def ensure_manager_role():
	"""Create the role, and make sure at least one person holds it.

	Theme control is deliberately not tied to System Manager, so that a client
	can hand it to one person without making them an administrator. But a role
	nobody holds is a locked door with the key thrown away, so on first install
	it is granted to Administrator, who can then pass it on.

	Never raises: a missing role is a permissions inconvenience, not a reason to
	fail a migrate.
	"""
	try:
		if not frappe.db.exists("Role", MANAGER_ROLE):
			frappe.get_doc(
				{
					"doctype": "Role",
					"role_name": MANAGER_ROLE,
					"desk_access": 1,
				}
			).insert(ignore_permissions=True)

		holders = frappe.get_all(
			"Has Role",
			filters={"role": MANAGER_ROLE, "parenttype": "User"},
			pluck="parent",
			limit=1,
		)
		if not holders and frappe.db.exists("User", "Administrator"):
			admin = frappe.get_doc("User", "Administrator")
			admin.append("roles", {"role": MANAGER_ROLE})
			admin.save(ignore_permissions=True)

		frappe.db.commit()
	except Exception:
		_log("Phenomenon UI: role setup failed")


def sync_standard_palettes(create_missing: bool = False):
	"""Never raises: a missing palette is a cosmetic loss, not a failed migrate."""
	try:
		if not frappe.db.exists("DocType", "Phenomenon UI Palette"):
			return

		# On a fresh install nothing exists yet, so everything is created. On a
		# later migrate only rows that are still present are refreshed, which is
		# what keeps a deliberate deletion deleted.
		first_run = create_missing or not frappe.db.exists("Phenomenon UI Palette", {"is_standard": 1})

		for name, accent, chrome, canvas in STANDARD_PALETTES:
			if frappe.db.exists("Phenomenon UI Palette", name):
				doc = frappe.get_doc("Phenomenon UI Palette", name)
				if not doc.is_standard:
					# A site has taken this name for its own palette. Theirs wins.
					continue
				if (doc.accent_color, doc.chrome_color, doc.canvas_color or "") == (
					accent,
					chrome,
					canvas,
				):
					continue
				doc.accent_color = accent
				doc.chrome_color = chrome
				doc.canvas_color = canvas
				doc.save(ignore_permissions=True)
			elif first_run:
				frappe.get_doc(
					{
						"doctype": "Phenomenon UI Palette",
						"palette_name": name,
						"accent_color": accent,
						"chrome_color": chrome,
						"canvas_color": canvas,
						"is_standard": 1,
					}
				).insert(ignore_permissions=True)

		frappe.db.commit()
	except Exception:
		_log("Phenomenon UI: palette seed failed")


def add_standard_palette(name: str):
	"""Create one standard palette on a site that predates it. Called from a patch.

	sync_standard_palettes() deliberately does not create missing rows on
	migrate, because a missing row may be one the site deleted. A patch runs
	once per site, so it can add a palette that is new in this release without
	ever resurrecting it afterwards.

	A site that already uses the name for a palette of its own keeps its own.
	"""
	try:
		if not frappe.db.exists("DocType", "Phenomenon UI Palette"):
			return
		if frappe.db.exists("Phenomenon UI Palette", name):
			return

		for palette_name, accent, chrome, canvas in STANDARD_PALETTES:
			if palette_name != name:
				continue
			frappe.get_doc(
				{
					"doctype": "Phenomenon UI Palette",
					"palette_name": palette_name,
					"accent_color": accent,
					"chrome_color": chrome,
					"canvas_color": canvas,
					"is_standard": 1,
				}
			).insert(ignore_permissions=True)

		frappe.db.commit()
	except Exception:
		_log("Phenomenon UI: palette patch failed")
