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

/** Centered cosmetics window. Tabs: Caps (cape + elytra pairs), Head (hats), Face (glasses). */
public class CosmeticsScreen extends Screen {
	private static final Identifier FLOWER = CherryCosmetics.id("textures/gui/flower.png");

	private static final int C_BG = 0xF2150B1B, C_BORDER = 0x90FF8FC8, C_PINK = 0xFFFF5FAA, C_PINK_DARK = 0xFFB83C86;
	private static final int C_TEXT = 0xFFFFF4FA, C_MUTED = 0xFFD9A0C8, C_TILE = 0xFF241330, C_TILE_HOVER = 0xFF331B44, C_WELL = 0xFF0E0714;
	private static final int TILE_W = 82, TILE_H = 96, GAP = 8;
	private static final Slot[] TABS = Slot.values();

	/** One tile: either a cape+elytra pair or a wearable. */
	private record Entry(String id, String name, CosmeticSet cape, WearableSet wear) {}

	private final BlossomEffect blossoms = new BlossomEffect();
	private Slot tab = Slot.CAPS;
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

	private Text tabLabel(Slot s) {
		return Text.translatable("gui.cherrycosmetics.tab." + s.key());
	}

	@Override
	protected void init() {
		ww = Math.min(5 * TILE_W + 4 * GAP + 32, width - 16);
		wh = Math.min(300, height - 16);
		wx = (width - ww) / 2;
		wy = (height - wh) / 2;
		gx = wx + 16;
		gy = wy + 50;
		gw = ww - 32;
		gh = wh - 50 - 44;
		cols = Math.max(1, (gw + GAP) / (TILE_W + GAP));
		rowsVisible = Math.max(1, (gh + GAP) / (TILE_H + GAP));
		btnY = wy + wh - 30;
		unequipX = wx + ww - 16 - btnW;
		equipX = unequipX - 8 - btnW;
		// tabs, right-aligned in the header
		int total = 0;
		for (int i = 0; i < TABS.length; i++) {
			tabW[i] = textRenderer.getWidth(tabLabel(TABS[i])) + 20;
			total += tabW[i] + (i > 0 ? 4 : 0);
		}
		int x = wx + ww - 16 - total;
		tabY = wy + 12;
		for (int i = 0; i < TABS.length; i++) {
			tabX[i] = x;
			x += tabW[i] + 4;
		}
		loadTab(tab);
	}

	private void loadTab(Slot slot) {
		tab = slot;
		List<Entry> list = new ArrayList<>();
		if (slot == Slot.CAPS) {
			for (CosmeticSet s : CosmeticRegistry.all()) list.add(new Entry(s.id(), s.name(), s, null));
		} else {
			for (WearableSet w : WearableRegistry.all()) if (w.slot() == slot) list.add(new Entry(w.id(), w.name(), null, w));
		}
		items = list;
		selected = ClientCosmeticState.get(slot);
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
			Text label = tabLabel(TABS[i]);
			ctx.drawTextWithShadow(textRenderer, label, tabX[i] + (tabW[i] - textRenderer.getWidth(label)) / 2, tabY + 6, active ? 0xFFFFFFFF : C_MUTED);
		}
		ctx.fill(wx + 14, wy + 42, wx + ww - 14, wy + 43, 0x33FF8FC8);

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

		// footer: status + buttons
		ctx.fill(wx + 14, wy + wh - 40, wx + ww - 14, wy + wh - 39, 0x33FF8FC8);
		String eq = ClientCosmeticState.get(tab);
		Entry equipped = findEntry(eq);
		Text status = equipped == null
			? Text.translatable("gui.cherrycosmetics.status.none")
			: Text.translatable("gui.cherrycosmetics.status.some", equipped.name());
		ctx.drawTextWithShadow(textRenderer, status, wx + 16, btnY + 6, C_MUTED);
		boolean canEquip = !selected.isEmpty() && !selected.equals(eq);
		boolean canUnequip = !eq.isEmpty();
		drawButton(ctx, equipX, btnY, Text.translatable("gui.cherrycosmetics.equip"), true, canEquip, mx, my);
		drawButton(ctx, unequipX, btnY, Text.translatable("gui.cherrycosmetics.unequip"), false, canUnequip, mx, my);
	}

	private Entry findEntry(String id) {
		if (id.isEmpty()) return null;
		for (Entry e : items) if (e.id().equals(id)) return e;
		return null;
	}

	private void drawTile(DrawContext ctx, Entry e, int x, int y, boolean hover) {
		boolean sel = e.id().equals(selected);
		boolean eq = e.id().equals(ClientCosmeticState.get(tab));
		if (sel) Gfx.roundedFill(ctx, x - 1, y - 1, TILE_W + 2, TILE_H + 2, 7, C_PINK);
		Gfx.roundedFill(ctx, x, y, TILE_W, TILE_H, 6, hover ? C_TILE_HOVER : C_TILE);
		Gfx.roundedFill(ctx, x + 4, y + 4, TILE_W - 8, 62, 4, C_WELL);
		if (e.cape() != null) {
			// cape: the 10x16 outer face of the 64x32 texture, drawn 3x; elytra: pre-rendered preview of the matching wings
			Gfx.tex(ctx, e.cape().capeTexture(), x + 9, y + 11, 30, 48, 1, 1, 10, 16, 64, 32);
			Gfx.tex(ctx, e.cape().previewTexture(), x + 36, y + 22, 42, 24, 0, 0, 96, 56, 96, 56);
		} else {
			Gfx.tex(ctx, e.wear().previewTexture(), x + (TILE_W - 58) / 2, y + 5, 58, 58, 0, 0, 96, 96, 96, 96);
		}
		ctx.drawTextWithShadow(textRenderer, textRenderer.trimToWidth(e.name(), TILE_W - 10), x + 6, y + 70, C_TEXT);
		Text sub = eq ? Text.translatable("gui.cherrycosmetics.equipped")
			: Text.translatable(e.cape() != null ? "gui.cherrycosmetics.pair" : "gui.cherrycosmetics.item");
		ctx.drawTextWithShadow(textRenderer, sub, x + 6, y + 83, eq ? C_PINK : C_MUTED);
	}

	private void drawButton(DrawContext ctx, int x, int y, Text label, boolean primary, boolean enabled, int mx, int my) {
		boolean hover = enabled && mx >= x && mx < x + btnW && my >= y && my < y + btnH;
		int bg = !enabled ? 0xFF2A1A33 : primary ? (hover ? C_PINK : C_PINK_DARK) : (hover ? C_TILE_HOVER : C_TILE);
		Gfx.roundedFill(ctx, x, y, btnW, btnH, 5, bg);
		int fg = enabled ? 0xFFFFFFFF : 0xFF7A6288;
		ctx.drawTextWithShadow(textRenderer, label, x + (btnW - textRenderer.getWidth(label)) / 2, y + 6, fg);
	}

	// ---------------------------------------------------------------- input
	// COMPAT: since 1.21.9 mouse/keyboard events are passed as Click / KeyInput records.
	@Override
	public boolean mouseClicked(Click click, boolean doubled) {
		if (click.button() == 0) {
			double mx = click.x(), my = click.y();
			String eq = ClientCosmeticState.get(tab);
			for (int i = 0; i < TABS.length; i++) {
				if (mx >= tabX[i] && mx < tabX[i] + tabW[i] && my >= tabY && my < tabY + tabH) {
					if (TABS[i] != tab) loadTab(TABS[i]);
					return true;
				}
			}
			if (my >= btnY && my < btnY + btnH) {
				if (mx >= equipX && mx < equipX + btnW && !selected.isEmpty() && !selected.equals(eq)) {
					ClientCosmeticState.set(tab, selected);
					return true;
				}
				if (mx >= unequipX && mx < unequipX + btnW && !eq.isEmpty()) {
					ClientCosmeticState.set(tab, "");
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
							if (doubled && !selected.equals(eq)) ClientCosmeticState.set(tab, selected); // double click = equip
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
