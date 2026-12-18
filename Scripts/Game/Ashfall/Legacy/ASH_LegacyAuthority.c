// No client-selected player, cost, destination slot or replacement. The controller owns requests.
// The same endpoint resolver is used for preview and server execution.
modded class ASH_PlayerRequestsComponent
{
	[RplProp(onRplName: "ASH_ApplyPolicy")]
	protected string m_ASHPolicy;

	string ASH_Policy() { return m_ASHPolicy; }

	protected void ASH_ApplyPolicy()
	{
		ASH_Legacy.Apply(this);
	}

	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (Replication.IsServer() && GetGame().InPlayMode())
		{
			m_ASHPolicy = ASH_Legacy.Policy();
			Replication.BumpMe();
		}
	}

	override void OnDelete(IEntity owner)
	{
		ASH_Legacy.Clear(this);
		if (m_ASHServer && s_ASHBusy)
		{
			GetGame().GetCallqueue().Remove(ASH_Timeout);
			s_ASHBusy.RemoveItem(m_ASHServer);
			m_ASHServer = null;
		}
		super.OnDelete(owner);
	}

	protected int m_ASHMoveNumber;
	protected int m_ASHLast;
	protected ref ASH_LegacyOperation m_ASHClient;
	protected ref ASH_LegacyOperation m_ASHServer;
	protected static ref array<ref ASH_LegacyOperation> s_ASHBusy = {};

	protected static RplId ASH_Id(IEntity entity)
	{
		if (!entity)
			return RplId.Invalid();
		RplComponent rpl = RplComponent.Cast(entity.FindComponent(RplComponent));
		if (!rpl)
			return RplId.Invalid();
		return rpl.Id();
	}

	protected static IEntity ASH_Entity(RplId id)
	{
		if (!id.IsValid())
			return null;
		RplComponent rpl = RplComponent.Cast(Replication.FindItem(id));
		if (!rpl)
			return null;
		return rpl.GetEntity();
	}

	bool ASH_Move(ASH_LegacyOperation operation, IEntity anchor, IEntity child, IEntity worn, bool take)
	{
		if (m_ASHClient || !operation.Item)
			return false;
		RplId actorId = ASH_Id(SCR_PlayerController.GetLocalControlledEntity());
		RplId id = ASH_Id(operation.Item);
		RplId anchorId = ASH_Id(anchor);
		RplId pack = ASH_Id(child);
		RplId bag = ASH_Id(worn);
		RplId other = ASH_Id(operation.Other);
		BaseInventoryStorageComponent original = ASH_Legacy.Parent(operation.Item);
		RplId source = RplId.Invalid();
		if (original)
			source = Replication.FindItemId(original);
		if (!actorId.IsValid() || !id.IsValid() || (anchor && !anchorId.IsValid()) || (child && !pack.IsValid()) || (worn && !bag.IsValid()) || (original && !source.IsValid()) || (operation.Other && !other.IsValid()))
			return false;
		m_ASHClient = operation;
		m_ASHMoveNumber++;
		// Encode direction in the sign to stay within the eight RPC arguments.
		int request = m_ASHMoveNumber;
		if (!take)
			request = -request;
		if (Replication.IsServer())
			RpcAsk_ASHMove(request, actorId, id, source, anchorId, pack, bag, other);
		else
			Rpc(RpcAsk_ASHMove, request, actorId, id, source, anchorId, pack, bag, other);
		return true;
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Server)]
	protected void RpcAsk_ASHMove(int request, RplId actorId, RplId id, RplId source, RplId anchorId, RplId pack, RplId bag, RplId other)
	{
		bool take = request > 0;
		int moveNumber = Math.AbsInt(request);
		if (moveNumber <= m_ASHLast)
			return;
		m_ASHLast = moveNumber;
		if (m_ASHServer || !ASH_Legacy.Gear())
		{
			ASH_Reply(moveNumber, false);
			return;
		}

		PlayerController controller = PlayerController.Cast(GetOwner());
		ChimeraCharacter actor = ChimeraCharacter.Cast(controller.GetControlledEntity());
		IEntity item = ASH_Entity(id);
		IEntity anchor = ASH_Entity(anchorId);
		IEntity child = ASH_Entity(pack);
		IEntity worn = ASH_Entity(bag);
		if (!actor || actor != ASH_Entity(actorId) || !item || (anchorId.IsValid() && !anchor) || (pack.IsValid() && !child) || (bag.IsValid() && !worn))
		{
			ASH_Reply(moveNumber, false);
			return;
		}

		BaseInventoryStorageComponent current = ASH_Legacy.Parent(item);
		if ((source.IsValid() && (!current || Replication.FindItemId(current) != source)) || (!source.IsValid() && current))
		{
			ASH_Reply(moveNumber, false);
			return;
		}

		ASH_LegacyOperation op = new ASH_LegacyOperation();
		op.Item = item;
		op.Actor = actor;
		op.Anchor = anchor;
		op.Child = child;
		op.MoveNumber = moveNumber;
		op.Requests = this;
		if (!ASH_Execute(op, child, worn, other, take))
			ASH_Reply(moveNumber, false);
	}

	protected bool ASH_Execute(ASH_LegacyOperation op, IEntity child, IEntity worn, RplId other, bool take)
	{
		ChimeraCharacter actor = op.Actor;
		IEntity anchor = op.Anchor;
		SCR_InventoryStorageManagerComponent manager = SCR_InventoryStorageManagerComponent.Cast(actor.FindComponent(SCR_InventoryStorageManagerComponent));
		if (!manager || !manager.ASH_Allowed() || !DlcManager.Get().CanUseEntity(actor, op.Item))
			return false;
		SCR_CharacterInventoryStorageComponent kit = manager.GetCharacterStorage();
		if (!kit || (worn && worn != kit.GetClothFromArea(LoadoutBackpackArea)))
			return false;

		ASH_LegacyEndpoint left = new ASH_LegacyEndpoint();
		ASH_LegacyEndpoint right = new ASH_LegacyEndpoint();
		right.Actor = actor;
		if (child && (!anchor || !ASH_Legacy.Settings().OpenCargoPacks || !ASH_LegacyStorage.IsPack(child)))
			return false;
		if (anchor)
		{
			BaseInventoryStorageComponent mount = ASH_LegacyUse.Mount(actor);
			if (mount && anchor == mount.GetOwner())
			{
				if (child || worn || !ASH_LegacyUse.Accessory(op.Item))
					return false;
				left.Store = mount;
			}
			else if (!ASH_LegacyStorage.WorldAccess(actor, anchor))
				return false;
			else if (ChimeraCharacter.Cast(anchor))
			{
				if (child)
					return false;
				left.Actor = anchor;
			}
			else
			{
				left.Store = SCR_UniversalInventoryStorageComponent.Cast(anchor.FindComponent(SCR_UniversalInventoryStorageComponent));
				if (!left.Store || !ASH_LegacyStorage.Accessible(left.Store))
					return false;
				if (child)
				{
					if (!ASH_LegacyStorage.IsCargo(left.Store) || ASH_Legacy.Parent(child) != left.Store)
						return false;
					left.Store = SCR_UniversalInventoryStorageComponent.Cast(child.FindComponent(SCR_UniversalInventoryStorageComponent));
					if (!left.Store || !ASH_LegacyStorage.Accessible(left.Store))
						return false;
				}
			}
		}

		if (worn)
		{
			BaseInventoryStorageComponent storage = SCR_UniversalInventoryStorageComponent.Cast(worn.FindComponent(SCR_UniversalInventoryStorageComponent));
			if (!storage || op.Item == worn || !ASH_LegacyStorage.Accessible(storage))
				return false;
			if (anchor)
			{
				right.Actor = null;
				right.Store = storage;
			}
			else
				left.Store = storage;
		}
		if (!anchor && !worn)
		{
			left.Ground = true;
			if (take)
			{
				if (!ASH_LegacyStorage.Loose(actor, op.Item))
					return false;
				left.Items.Insert(op.Item);
			}
		}
		else
			left.Read();
		right.Read();
		ASH_LegacyEndpoint from = right;
		ASH_LegacyEndpoint to = left;
		if (take)
		{
			from = left;
			to = right;
		}
		IEntity partner = to.Exchange(op.Item);
		if (!from.Contains(op.Item) || ASH_Id(partner) != other || (partner && !other.IsValid()))
			return false;

		foreach (ASH_LegacyOperation busy : s_ASHBusy)
		{
			if (busy.Actor == actor || busy.Item == op.Item || (anchor && (busy.Item == anchor || busy.Anchor == anchor)) || busy.Anchor == op.Item || busy.Other == op.Item || (child && busy.Item == child) || busy.Child == op.Item)
				return false;
		}

		m_ASHServer = op;
		s_ASHBusy.Insert(op);
		GetGame().GetCallqueue().CallLater(ASH_Timeout, 15000, false, op);
		if (!from.Move(manager, to, op) && m_ASHServer == op)
			ASH_Finish(op, false);
		return true;
	}

	protected void ASH_Timeout(ASH_LegacyOperation op)
	{
		if (op == m_ASHServer)
		{
			Print("[Legacy] Transfer callback expired. Refreshing actual state without retry.", LogLevel.WARNING);
			ASH_Finish(op, false);
		}
	}

	void ASH_Finish(ASH_LegacyOperation op, bool result)
	{
		if (m_ASHServer != op)
			return;
		GetGame().GetCallqueue().Remove(ASH_Timeout);
		s_ASHBusy.RemoveItem(op);
		m_ASHServer = null;
		if (result && (!op.Item || ASH_Legacy.Parent(op.Item) != op.Destination || (op.Swapping && (!op.Other || ASH_Legacy.Parent(op.Other) != op.Original))))
		{
			Print("[Legacy] Transfer callback and actual storage disagree. Reconcile from entities.", LogLevel.WARNING);
			result = false;
		}
		ASH_Reply(op.MoveNumber, result);
	}

	protected void ASH_Reply(int moveNumber, bool success)
	{
		if (GetOwner() == GetGame().GetPlayerController())
			RpcDo_ASHResult(moveNumber, success);
		else
			Rpc(RpcDo_ASHResult, moveNumber, success);
	}

	[RplRpc(RplChannel.Reliable, RplRcver.Owner)]
	protected void RpcDo_ASHResult(int moveNumber, bool success)
	{
		if (!m_ASHClient || moveNumber != m_ASHMoveNumber)
			return;
		ASH_LegacyOperation completed = m_ASHClient;
		m_ASHClient = null;
		if (completed.Menu)
			completed.Menu.Finished(completed, success);
	}
}
