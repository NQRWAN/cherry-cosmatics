package dev.cherry.cosmetics;

/** The menu tabs / equip slots. Add a value here (plus a tab label in the lang files) to create a new category. */
public enum Slot {
	CAPS, HEAD, FACE;

	public String key() {
		return name().toLowerCase();
	}

	public static Slot fromKey(String key) {
		for (Slot s : values()) if (s.key().equals(key)) return s;
		return null;
	}
}
