"""Populate parts and run SCAD, SolidCraft and the existing project actions."""

def main(**kwargs):
    kwargs.setdefault("filter", "oobb_part_hinge_")
    kwargs["run_oomp_populate"] = True

    kwargs["run_oomp"] = True

    kwargs.setdefault("run_action", True)

    kwargs["run_scad"] = True
    # True: native recipe; False: off; "working_scad": share SCAD definitions.
    kwargs.setdefault("run_solidcraft", "working_scad")

    kwargs["run_svg"] = True
    kwargs.setdefault("render_blender", True)

    kwargs["generate_stl"] = True

    # Rebuild native CAD and all selected exports from the recipe every run.
    kwargs["export_extras"] = kwargs.get("export_extras", True)  # STEP and PNG previews.
    kwargs["export_stl"] = kwargs.get("export_stl", True)
    kwargs["verify_solidcraft"] = kwargs.get("verify_solidcraft", False)

    slice_projects = kwargs.pop("slice_projects", False)
    import working
    working.run(**kwargs)
    import working_hinge
    working_hinge.main(filter=kwargs["filter"], render=kwargs["render_blender"])
    if kwargs["render_blender"]:
        import working_3mf
        working_3mf.main(slice_projects=slice_projects)
        import working_lifestyle
        working_lifestyle.main(filter=kwargs["filter"])
        import working_assembly
        working_assembly.main(filter=kwargs["filter"])
    from helper._framework.discovery import ROOT
    from helper._framework.documentation import generate_documentation
    generate_documentation(ROOT)
    from action_generate_readmes import generate
    generate(ROOT)

if __name__ == '__main__':
    kwargs = {}
    main(**kwargs)
    import working_showcase
    working_showcase.main(render=True)
