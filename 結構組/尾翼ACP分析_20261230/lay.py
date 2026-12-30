import traceback
W=r'D:/ANSYS_work/20261230/acp/'; o=open(W+'lay.txt','w')
try:
    db.set_unit_system('si') if False else None
    m=db.import_model(name='fin',path=W+'fin.cdb',format='ansys:cdb',ignored_entities=['materials','shell_sections'],unit_system_type='si')
    o.write(str(m.unit_system)+'\n'); md=m.material_data
    mat=md.create_material(name='T300_epoxy_UD',ply_type='regular',E1=135e9,E2=10e9,E3=10e9,nu12=.30,nu23=.40,nu13=.30,G12=5.0e9,G23=3.6e9,G31=5.0e9,rho=1600.)
    fab=md.create_fabric(name='T300_ply',material=mat,thickness=0.00313/26)
    ros=m.create_rosette('span',origin=(0.12,0.,0.),dir1=(0.,1.,0.),dir2=(-1.,0.,0.),rosette_type='PARALLEL')
    es=m.element_sets['All_Elements']
    oss=m.create_oriented_selection_set(name='OSS',orientation_point=(0.12,0.05,0.),orientation_direction=(0.,0.,1.),element_sets=[es],rosettes=[ros],rosette_selection_method='minimum_angle')
    g=m.create_modeling_group(name='fin26')
    h=[-45,45,-45,45,-45,45,0,0,0,90,0,90,90]; p=h+h[::-1]
    for i,a in enumerate(p,1): g.create_modeling_ply(name='P%02d_%d'%(i,a),ply_material=fab,oriented_selection_sets=[oss],ply_angle=float(a),number_of_layers=1)
    m.update(); 
    o.write('plies %d\n'%len(g.plies if hasattr(g,'plies') else g.modeling_plies))
    m.save_analysis_model(W+'fin_acp.cdb'); m.save(W+'fin.acph5') if False else db.save(W+'fin_acp.acph5') if False else m.save(W+'fin_acp.acph5')
    o.write('OK\n')
except Exception: o.write(traceback.format_exc())
o.close()
