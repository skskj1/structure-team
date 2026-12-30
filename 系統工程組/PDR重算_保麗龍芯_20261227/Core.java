import info.openrocket.core.startup.OpenRocketCore; import info.openrocket.core.file.*; import info.openrocket.core.document.*; import info.openrocket.core.logging.*; import info.openrocket.core.material.Material; import info.openrocket.core.rocketcomponent.*; import info.openrocket.core.util.*; import java.io.*;
// 撰寫：◆CC 2026-12-27。V11 空腔段放 Ø120×700 mm 保麗龍芯，外圈照灌發泡 AB 膠。芯在空腔軸向置中，所以用等效密度代表，體積與重心位置不變。
// 用法：Core <in.ork> <out.ork 或 -> <AB 膠 kg/m3> <保麗龍 kg/m3> <芯直徑 mm，0 為不放> <芯長 mm>
public class Core { public static void main(String[] a) throws Exception { OpenRocketCore.initialize(); OpenRocketDocument d=new GeneralRocketLoader(new File(a[0])).load();
 double pu=Double.parseDouble(a[2]),eps=Double.parseDouble(a[3]),D=Double.parseDouble(a[4])/1000,L=Double.parseDouble(a[5])/1000,vc=Math.PI/4*D*D*L,tot=0; int n=0;
 for(RocketComponent c:d.getRocket()) if(c instanceof StructuralComponent||c instanceof MassObject){ Material m; try{ m=(Material)c.getClass().getMethod("getMaterial").invoke(c);}catch(NoSuchMethodException e){continue;} if(Math.abs(m.getDensity()-65)>1e-6)continue;
  double v=c.getComponentMass()/65; Coordinate p=new Coordinate(0,0,0); double z=((CoordinateIF)java.lang.reflect.Array.get(c.toAbsolute(p),0)).getX(); boolean cav=z<1.9; double r=cav?((v-vc)*pu+vc*eps)/v:pu; if(cav)n++;
  c.getClass().getMethod("setMaterial",Material.class).invoke(c,Material.newMaterial(Material.Type.BULK,cav&&vc>0?"AB 膠加保麗龍芯（等效，EST）":"PU-817 發泡 AB 膠（EST）",r,true)); tot+=c.getComponentMass();
  System.out.printf("FOAM %s | z=%.1f len=%.1f mm | %.3f L | eq %.2f kg/m3 | %.4f kg | ovr=%b%n",c.getName(),z*1000,c.getLength()*1000,v*1000,r,c.getComponentMass(),c.isMassOverridden()); }
 System.out.printf("CORE %.3f L, SUM %.4f kg, cavity parts %d%n",vc*1000,tot,n); if(!a[1].equals("-")) new GeneralRocketSaver().save(new File(a[1]),d,new StorageOptions(),x->{}); System.exit(0);} }
