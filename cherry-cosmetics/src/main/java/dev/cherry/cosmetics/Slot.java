package dev.cherry.cosmetics;

/** Independent cosmetic equip slots. Sakura is a menu filter, not an equip slot. */
public enum Slot {
	CAPS, HEAD, FACE, BACK;

	public String key() {
		return name().toLowerCase(java.util.Locale.ROOT);
	}

	public static Slot fromKey(String key) {
		for (Slot s : values()) if (s.key().equals(key)) return s;
		return null;
	}
}
