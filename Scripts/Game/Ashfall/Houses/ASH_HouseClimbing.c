modded class SCR_CharacterControllerComponent
{
	override bool CanJumpClimb()
	{
		if (!super.CanJumpClimb())
			return false;

		return !ASH_HouseLockComponent.BlocksClimbing(GetCharacter());
	}
}
