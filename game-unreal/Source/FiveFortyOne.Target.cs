using UnrealBuildTool;
public class FiveFortyOneTarget : TargetRules
{
	public FiveFortyOneTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game; DefaultBuildSettings = BuildSettingsVersion.Latest; IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.Add("FiveFortyOne");
	}
}
