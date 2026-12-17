package dev.cherry.cosmetics.client.gui;

import dev.cherry.cosmetics.CherryCosmetics;
import dev.cherry.cosmetics.CosmeticSet;
import dev.cherry.cosmetics.Slot;
import dev.cherry.cosmetics.WearableSet;
import dev.cherry.cosmetics.client.CherryCosmeticsClient;
import dev.cherry.cosmetics.client.ClientCosmeticState;
import dev.cherry.cosmetics.client.CosmeticRegistry;
import dev.cherry.cosmetics.client.WearableRegistry;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.gui.Click;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.input.KeyInput;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

/** Centered Cherry window with Cape, Head, Face, Back and Sakura collection tabs. */
public class CosmeticsScreen extends Screen {
	private static final Identifier FLOWER = CherryCosmetics.id("textures/gui/flower.png");

	private static final int C_BG = 0xF2150B1B, C_BORDER = 0x90FF8FC8, C_PINK = 0xFFFF5FAA, C_PINK_DARK = 0xFFB83C86;
	private static final int C_TEXT = 0xFFFFF4FA, C_MUTED = 0xFFD9A0C8, C_TILE = 0xFF241330, C_TILE_HOVER = 0xFF331B44, C_WELL = 0xFF0E0714;
	private static final int TILE_W = 90, TILE_H = 103, GAP = 8;
	private enum Tab {
        CAPS(Slot.CAPS), HEAD(Slot.HEAD), FACE(Slot.FACE), BACK(Slot.BACK), SAKURA(null);
        final Slot slot;
        Tab(Slot slot) { this.slot = slot; }
        String key() { return name().toLowerCase(java.util.Locale.ROOT); }
    }
    private static final Tab[] TABS = Tab.values();

	/** One tile: either a cape or a wearable. */
	private record Entry(String id, String name, CosmeticSet cape, WearableSet wear) {}

	private final BlossomEffect blossoms = new BlossomEffect();
	private Tab tab = Tab.CAPS;
	private List<Entry> items = List.of();
	private String selected = "";
	private int scrollRows = 0;

	// layout (computed in init, adapts to the window size)
	private int wx, wy, ww, wh, gx, gy, gw, gh, cols, rowsVisible;
	private int btnW = 100, btnH = 20, equipX, unequipX, btnY;
	private final int[] tabX = new int[TABS.length], tabW = new int[TABS.length];
	private int tabY, tabH = 20;

	public CosmeticsScreen() {
		super(Text.translatable("gui.cherrycosmetics.title"));
	}

	private Text tabLabel(Tab s) {
		return Text.translatable("gui.cherrycosmetics.tab." + s.key());
	}

	@Override
	protected void init() {
		ww = Math.min(5 * TILE_W + 4 * GAP + 36, width - 16);
		wh = Math.min(350, height - 16);
		wx = (width - ww) / 2;
		wy = (height - wh) / 2;
		gx = wx + 16;
		gy = wy + 70;
		gw = ww - 36;
		gh = Math.max(1, wh - 70 - 44);
		cols = Math.max(1, (gw + GAP) / (TILE_W + GAP));
		rowsVisible = Math.max(1, (gh + GAP) / (TILE_H + GAP));
		btnW = Math.min(100, Math.max(54, (ww - 40) / 3));
		btnY = wy + wh - 30;
		unequipX = wx + ww - 16 - btnW;
		equipX = unequipX - 8 - btnW;
        // A separate full-width tab row leaves the title readable with five categories.
        int tabArea = ww - 28 - (TABS.length - 1) * 4;
        int x = wx + 14;
        tabY = wy + 39;
        for (int i = 0; i < TABS.length; i++) {
            tabW[i] = tabArea / TABS.length + (i < tabArea % TABS.length ? 1 : 0);
            tabX[i] = x;
            x += tabW[i] + 4;
        }
		loadTab(tab);
	}

	private void loadTab(Tab next) {
		tab = next;
		List<Entry> list = new ArrayList<>();
		if (next == Tab.CAPS) {
			for (CosmeticSet s : CosmeticRegistry.all()) list.add(new Entry(s.id(), s.name(), s, null));
		} else {
			for (WearableSet w : WearableRegistry.all()) if (next == Tab.SAKURA ? w.sakura() : w.slot() == next.slot) list.add(new Entry(w.id(), w.name(), null, w));
		}
		items = list;
		selected = next.slot == null ? "" : ClientCosmeticState.get(next.slot);
		if (findEntry(selected) == null) selected = "";
		scrollRows = 0;
		clampScroll();
	}

	private int totalRows() {
		return (items.size() + cols - 1) / cols;
	}

	private void clampScroll() {
		scrollRows = Math.max(0, Math.min(scrollRows, totalRows() - rowsVisible));
	}

	private int gridLeft() {
		int gridW = cols * TILE_W + (cols - 1) * GAP;
		return gx + (gw - gridW) / 2;
	}

	@Override
	public boolean shouldPause() {
		return false; // keeps the blossoms (and the world) running
	}

	/** Our own background is drawn in render(); this prevents the default blur/dim. */
	@Override
	public void renderBackground(DrawContext ctx, int mouseX, int mouseY, float delta) {}

	@Override
	public void render(DrawContext ctx, int mx, int my, float delta) {
		ctx.fillGradient(0, 0, width, height, 0xCC1A0C24, 0xCC0A0510);
		blossoms.render(ctx, width, height, false);
		drawWindow(ctx, mx, my);
		blossoms.render(ctx, width, height, true);
	}

	private void drawWindow(DrawContext ctx, int mx, int my) {
		Gfx.roundedFill(ctx, wx - 1, wy - 1, ww + 2, wh + 2, 9, C_BORDER);
		Gfx.roundedFill(ctx, wx, wy, ww, wh, 8, C_BG);

		// header: logo, name, tabs
		Gfx.tex(ctx, FLOWER, wx + 14, wy + 9, 24, 24, 0, 0, 32, 32, 32, 32);
		var m = ctx.getMatrices();
		m.pushMatrix();
		m.translate(wx + 44, wy + 13);
		m.scale(1.5f, 1.5f);
		ctx.drawTextWithShadow(textRenderer, title, 0, 0, C_TEXT);
		m.popMatrix();
		for (int i = 0; i < TABS.length; i++) {
			boolean active = TABS[i] == tab;
			boolean hover = mx >= tabX[i] && mx < tabX[i] + tabW[i] && my >= tabY && my < tabY + tabH;
			Gfx.roundedFill(ctx, tabX[i], tabY, tabW[i], tabH, 6, active ? C_PINK : hover ? C_TILE_HOVER : C_TILE);
			String label = textRenderer.trimToWidth(tabLabel(TABS[i]).getString(), Math.max(1, tabW[i] - 6));
			ctx.drawTextWithShadow(textRenderer, label, tabX[i] + (tabW[i] - textRenderer.getWidth(label)) / 2, tabY + 6, active ? 0xFFFFFFFF : C_MUTED);
		}
		ctx.fill(wx + 14, wy + 64, wx + ww - 14, wy + 65, 0x33FF8FC8);

		// grid (scrollable)
		ctx.enableScissor(gx - 2, gy - 2, gx + gw + 2, gy + gh + 2);
		int left = gridLeft();
		for (int r = 0; r < rowsVisible + 1; r++) {
			for (int c = 0; c < cols; c++) {
				int idx = (scrollRows + r) * cols + c;
				if (idx >= items.size()) break;
				int x = left + c * (TILE_W + GAP);
				int y = gy + r * (TILE_H + GAP);
				boolean hover = mx >= x && mx < x + TILE_W && my >= y && my < y + TILE_H && my >= gy && my < gy + gh;
				drawTile(ctx, items.get(idx), x, y, hover);
			}
		}
		ctx.disableScissor();
        if (totalRows() > rowsVisible) {
            int sx = wx + ww - 12;
            int thumb = Math.max(10, gh * rowsVisible / totalRows());
            int top = gy + (gh - thumb) * scrollRows / (totalRows() - rowsVisible);
            Gfx.roundedFill(ctx, sx, gy, 3, gh, 1, C_TILE);
            Gfx.roundedFill(ctx, sx, top, 3, thumb, 1, C_PINK);
        }

		// footer: status + buttons
		ctx.fill(wx + 14, wy + wh - 40, wx + ww - 14, wy + wh - 39, 0x33FF8FC8);
        Entry chosen = findEntry(selected);
        Slot activeSlot = tab.slot != null ? tab.slot : chosen == null ? null : entrySlot(chosen);
        String eq = activeSlot == null ? "" : ClientCosmeticState.get(activeSlot);
        Entry equipped = findEntry(eq);
        Text status = equipped == null
            ? Text.translatable(tab == Tab.SAKURA && chosen == null ? "gui.cherrycosmetics.select_item" : "gui.cherrycosmetics.status.none")
            : Text.translatable("gui.cherrycosmetics.status.some", equipped.name());
        String statusText = textRenderer.trimToWidth(status.getString(), Math.max(1, equipX - wx - 22));
        ctx.drawTextWithShadow(textRenderer, statusText, wx + 16, btnY + 6, C_MUTED);
        boolean canEquip = chosen != null && !isEquipped(chosen);
        boolean canUnequip = activeSlot != null && !eq.isEmpty() && (tab != Tab.SAKURA || chosen != null && isEquipped(chosen));
		drawButton(ctx, equipX, btnY, Text.translatable("gui.cherrycosmetics.equip"), true, canEquip, mx, my);
		drawButton(ctx, unequipX, btnY, Text.translatable("gui.cherrycosmetics.unequip"), false, canUnequip, mx, my);
	}

    private Slot entrySlot(Entry entry) {
        return entry.cape() != null ? Slot.CAPS : entry.wear().slot();
    }

    private boolean isEquipped(Entry entry) {
        return entry.id().equals(ClientCosmeticState.get(entrySlot(entry)));
    }

	private Entry findEntry(String id) {
		if (id.isEmpty()) return null;
		for (Entry e : items) if (e.id().equals(id)) return e;
		return null;
	}

	private void drawTile(DrawContext ctx, Entry e, int x, int y, boolean hover) {
		boolean sel = e.id().equals(selected);
		boolean eq = isEquipped(e);
		if (sel) Gfx.roundedFill(ctx, x - 1, y - 1, TILE_W + 2, TILE_H + 2, 7, C_PINK);
		Gfx.roundedFill(ctx, x, y, TILE_W, TILE_H, 6, hover ? C_TILE_HOVER : C_TILE);
		Gfx.roundedFill(ctx, x + 4, y + 4, TILE_W - 8, 71, 4, C_WELL);
		if (e.cape() != null) {
			// Cape only: wings keep their original Minecraft texture.
            Gfx.tex(ctx, e.cape().capeTexture(), x + (TILE_W - 40) / 2, y + 7, 40, 64, 1, 1, 10, 16, 64, 32);
		} else {
			Gfx.tex(ctx, e.wear().previewTexture(), x + (TILE_W - 70) / 2, y + 4, 70, 70, 0, 0, 128, 128, 128, 128);
		}
		ctx.drawTextWithShadow(textRenderer, textRenderer.trimToWidth(e.name(), TILE_W - 10), x + 6, y + 79, C_TEXT);
		Text sub = eq ? Text.translatable("gui.cherrycosmetics.equipped")
			: Text.translatable(e.cape() != null ? "gui.cherrycosmetics.pair" : "gui.cherrycosmetics.item");
		ctx.drawTextWithShadow(textRenderer, sub, x + 6, y + 92, eq ? C_PINK : C_MUTED);
	}

	private void drawButton(DrawContext ctx, int x, int y, Text label, boolean primary, boolean enabled, int mx, int my) {
		boolean hover = enabled && mx >= x && mx < x + btnW && my >= y && my < y + btnH;
		int bg = !enabled ? 0xFF2A1A33 : primary ? (hover ? C_PINK : C_PINK_DARK) : (hover ? C_TILE_HOVER : C_TILE);
		Gfx.roundedFill(ctx, x, y, btnW, btnH, 5, bg);
		int fg = enabled ? 0xFFFFFFFF : 0xFF7A6288;
		String visible = textRenderer.trimToWidth(label.getString(), Math.max(1, btnW - 8));
		ctx.drawTextWithShadow(textRenderer, visible, x + (btnW - textRenderer.getWidth(visible)) / 2, y + 6, fg);
	}

	// ---------------------------------------------------------------- input
	// COMPAT: since 1.21.9 mouse/keyboard events are passed as Click / KeyInput records.
	@Override
	public boolean mouseClicked(Click click, boolean doubled) {
		if (click.button() == 0) {
			double mx = click.x(), my = click.y();
			Entry chosen = findEntry(selected);
			Slot activeSlot = tab.slot != null ? tab.slot : chosen == null ? null : entrySlot(chosen);
			for (int i = 0; i < TABS.length; i++) {
				if (mx >= tabX[i] && mx < tabX[i] + tabW[i] && my >= tabY && my < tabY + tabH) {
					if (TABS[i] != tab) loadTab(TABS[i]);
					return true;
				}
			}
			if (my >= btnY && my < btnY + btnH) {
				if (mx >= equipX && mx < equipX + btnW && chosen != null && !isEquipped(chosen)) {
					ClientCosmeticState.set(entrySlot(chosen), selected);
					return true;
				}
				if (mx >= unequipX && mx < unequipX + btnW && activeSlot != null && !ClientCosmeticState.get(activeSlot).isEmpty() && (tab != Tab.SAKURA || chosen != null && isEquipped(chosen))) {
					ClientCosmeticState.set(activeSlot, "");
					return true;
				}
			}
			if (my >= gy && my < gy + gh) {
				int left = gridLeft();
				for (int r = 0; r < rowsVisible + 1; r++) {
					for (int c = 0; c < cols; c++) {
						int idx = (scrollRows + r) * cols + c;
						if (idx >= items.size()) break;
						int x = left + c * (TILE_W + GAP), y = gy + r * (TILE_H + GAP);
						if (mx >= x && mx < x + TILE_W && my >= y && my < y + TILE_H) {
							selected = items.get(idx).id();
							if (doubled && !isEquipped(items.get(idx))) ClientCosmeticState.set(entrySlot(items.get(idx)), selected); // double click = equip
							return true;
						}
					}
				}
			}
		}
		return super.mouseClicked(click, doubled);
	}

	@Override
	public boolean mouseScrolled(double mouseX, double mouseY, double horizontal, double vertical) {
		scrollRows -= (int) Math.signum(vertical);
		clampScroll();
		return true;
	}

	@Override
	public boolean keyPressed(KeyInput input) {
		// the same key that opens the menu also closes it (ESC works through super)
		if (CherryCosmeticsClient.OPEN_KEY.matchesKey(input)) {
			close();
			return true;
		}
		return super.keyPressed(input);
	}
}
