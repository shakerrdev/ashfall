// Pool frame children for both displays. A redraw rebinds instances, never inventory state.
class ASH_LegacyTile : ScriptedWidgetEventHandler
{
	Widget Root;
	Widget Fill;
	TextWidget Label;
	ItemPreviewWidget Preview;
	IEntity Entity;
	ASH_LegacyGearUI Menu;
	string Command;
	int Index;
	bool Grid;
	int RestColor;
	bool Hover;

	void ASH_LegacyTile(Widget parent, ASH_LegacyGearUI menu)
	{
		Root = GetGame().GetWorkspace().CreateWidgets("{BA1148027100D101}UI/layouts/Menus/Ashfall/ASH_LegacyTile.layout", parent);
		Fill = Root.FindAnyWidget("Fill");
		Label = TextWidget.Cast(Root.FindAnyWidget("Label"));
		Preview = ItemPreviewWidget.Cast(Root.FindAnyWidget("Preview"));
		Fill.SetFlags(WidgetFlags.IGNORE_CURSOR);
		Label.SetFlags(WidgetFlags.IGNORE_CURSOR);
		Preview.SetFlags(WidgetFlags.IGNORE_CURSOR);
		Preview.SetVisible(false);
		FrameSlot.SetOffsets(Fill, 0, 0, 0, 0);
		FrameSlot.SetOffsets(Preview, 2, 2, 2, 2);
		FrameSlot.SetOffsets(Label, 5, 0, 5, 0);
		Menu = menu;
		if (menu)
			Root.AddHandler(this);
		else
			Root.SetFlags(WidgetFlags.IGNORE_CURSOR);
	}

	void ShowItem(IEntity entity)
	{
		if (Entity == entity && entity)
			return;
		ChimeraWorld world = ChimeraWorld.CastFrom(GetGame().GetWorld());
		if (world && world.GetItemPreviewManager() && (entity || Preview.IsVisible()))
			world.GetItemPreviewManager().SetPreviewItem(Preview, entity);
		Entity = entity;
		Preview.SetVisible(entity != null);
	}

	void Tint()
	{
		int color = RestColor;
		if (Hover && !Command.IsEmpty())
			color = 0xFF374C1E;
		Fill.SetColor(Color.FromInt(color));
	}

	override bool OnMouseEnter(Widget w, int x, int y)
	{
		Hover = true;
		Tint();
		return true;
	}

	override bool OnMouseLeave(Widget w, Widget enterW, int x, int y)
	{
		Hover = false;
		Tint();
		return true;
	}

	override bool OnMouseButtonDown(Widget w, int x, int y, int button)
	{
		if (Menu && !Command.IsEmpty())
			Menu.Click(Command, Index, button);
		return true;
	}

	override bool OnMouseWheel(Widget w, int x, int y, int wheel)
	{
		if (Menu)
		{
			if (Grid)
				Menu.Scroll(wheel, -3);
			else
				Menu.Scroll(wheel, Index);
		}
		return true;
	}
}

class ASH_LegacyTiles
{
	protected ref array<ref ASH_LegacyTile> m_Tiles = {};
	protected Widget m_Root;
	protected ASH_LegacyGearUI m_Menu;
	protected int m_Next;
	float Scale;

	void ASH_LegacyTiles(Widget root, ASH_LegacyGearUI menu = null)
	{
		m_Root = root;
		m_Menu = menu;
		Scale = ASH_Legacy.Settings().Scale;
	}

	void Begin()
	{
		m_Next = 0;
	}

	void Draw(float x, float y, float width, float height, string label, int tint = 0x00141711, string command = "", int index = -1, IEntity item = null, int font = 19, int ink = 0xFFFFFFFF)
	{
		if (m_Next == m_Tiles.Count())
			m_Tiles.Insert(new ASH_LegacyTile(m_Root, m_Menu));
		ASH_LegacyTile tile = m_Tiles[m_Next++];
		tile.Root.SetVisible(true);
		float ax = 0.5;
		float ay = 0.5;
		if (!m_Menu && x != 0)
		{
			ax = 0.04;
			ay = 0.29;
		}
		FrameSlot.SetAnchorMin(tile.Root, ax, ay);
		FrameSlot.SetAnchorMax(tile.Root, ax, ay);
		FrameSlot.SetPos(tile.Root, x * Scale, y * Scale);
		FrameSlot.SetSize(tile.Root, width * Scale, height * Scale);
		tile.RestColor = tint;
		tile.Label.SetText(label);
		tile.Label.SetColor(Color.FromInt(ink));
		tile.Label.SetDesiredFontSize(font * Scale);
		tile.Label.SetMinFontSize(Math.Min(14, font) * Scale);
		tile.Label.SetTextWrapping(y == 258);
		tile.Command = command;
		tile.Tint();
		tile.Index = index;
		tile.Grid = x >= -48 && y < 258;
		tile.ShowItem(item);
	}

	void End()
	{
		for (int n = m_Next; n < m_Tiles.Count(); n++)
		{
			m_Tiles[n].Hover = false;
			m_Tiles[n].ShowItem(null);
			m_Tiles[n].Root.SetVisible(false);
		}
	}
}
