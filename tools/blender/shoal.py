from pathlib import Path
collection_name='locations'
exec(Path(__file__).with_name("model_tools.py").read_text())
species=[('Perch','95ad43',.25,.12),('Trout','798a70',.21,.115),('Koi','ee7b39',.29,.156),('Bluegill','378f93',.38,.13),('Bass','487546',.263,.142),('Carp','cd9438',.31,.185),('Flounder','ad945f',.102,.31),('Mackerel','286894',.186,.118),('Cod','a58b55',.258,.145),('Snapper','dc4a41',.294,.127),('Tuna','3d5c84',.292,.186),('Marlin','1c4070',.14,.098)]
fish=[]
for i,(key,col,h,w) in enumerate(species):
    scale=material(key+'Scale',col,.28,.25)
    belly=material(key+'Belly','f5d8b7',.13,.4)
    for s in [-1,1]:
        def loop(y,r):return [(w*r*cos(j*pi/10),y,h*r*s*sin(j*pi/10)) for j in range(11)]
        loft([loop(y,r) for y,r in [(-.35,.17),(-.18,.55),(.025,.93),(.2,1),(.36,.66),(.49,.2)]],scale if s>0 else belly)
        panel([(0,-.36,0),(0,-.56,h*s*.93),(0,-.49,0),(0,-.55,-h*s*.9)],scale)
        panel([(0,-.17,h*.58*s),(0,-.09,h*1.51*s),(0,.16,h*.88*s)],scale)
        panel([(w*s,.15,0),(w*s*.8,0,0),(w*s*1.4,-.18,-h*.45)],scale)
        rod((w*.6*s,.337,h*.29),(w*.83*s,.337,h*.29),.036,white,10)
        rod((w*.82*s,.337,h*.29),(w*.86*s,.337,h*.29),.023,seal,10)
        if i in [0,2,4,7,8]:
            for j in range(5):rod((0,j*.064-.115,h*.72),(w*.99*s,j*.064-.085,.008),.013,amber if i==2 else glass)
    if key=='Marlin':rod((0,.45,0),(0,.84,.038),.021,rim)
    fish.append(finish(key))
bpy.ops.export_scene.gltf(filepath=str(folder/'Shoal.glb'),export_format='GLB')
for i,obj in enumerate(fish):obj.location.x=i
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(source/'Shoal.blend'),compress=True)
