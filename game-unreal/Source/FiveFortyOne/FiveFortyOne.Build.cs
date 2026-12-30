using UnrealBuildTool;
public class FiveFortyOne : ModuleRules
{
	public FiveFortyOne(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs; CppStandard = CppStandardVersion.Cpp20; bUseUnity = false;
		if (Target.Configuration == UnrealTargetConfiguration.Shipping) ForceIncludeFiles.Add(System.IO.Path.Combine(ModuleDirectory, "FFShip.h"));
		PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "InputCore", "ImageCore", "RenderCore", "RHI", "UMG", "Slate", "SlateCore", "ApplicationCore", "Niagara", "AudioMixer", "HTTP", "Json", "ProceduralMeshComponent" });
	}
}
