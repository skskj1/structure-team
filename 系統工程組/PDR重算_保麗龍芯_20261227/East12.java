import info.openrocket.core.startup.OpenRocketCore;
import info.openrocket.core.file.GeneralRocketLoader;
import info.openrocket.core.document.OpenRocketDocument;
import info.openrocket.core.document.Simulation;
import info.openrocket.core.rocketcomponent.*;
import info.openrocket.core.simulation.*;
import java.io.*;
import java.util.*;

// 撰寫：◆CC 2026-12-27。保麗龍芯版，由 East11.java 改；環境變數 CASE 指定只跑哪些工況（逗號分隔），由 系統工程組_朝東重跑110_20261221.java 改。用法（單檔執行，classpath 指向 openrocket-mcp-support 的 lib）：
// java -cp "<lib>/*" 本檔 <ork> cases <out.csv> ｜ <ork> extra <out.csv> ｜ <ork> mc <from> <to> <out.csv>
// 模型只讀進記憶體，不存回 .ork。
public class East12 {
    static final double AZ_EAST = Math.PI / 2;
    static final double[][] ZONE = { // 附件06 安全回收區域 A..G，換算為相對發射點 (東 m, 北 m)
        {2036, -1895}, {921, -1895}, {-51, -136}, {-51, 142}, {921, 1840}, {2036, 1840}, {2807, 19}};

    static boolean inside(double e, double n) {
        boolean c = false;
        for (int i = 0, j = ZONE.length - 1; i < ZONE.length; j = i++) {
            double[] a = ZONE[i], b = ZONE[j];
            if ((a[1] > n) != (b[1] > n) && e < (b[0] - a[0]) * (n - a[1]) / (b[1] - a[1]) + a[0]) c = !c;
        }
        return c;
    }

    static double at(FlightDataBranch br, FlightDataType t, double time) {
        List<Double> ts = br.get(FlightDataType.TYPE_TIME), v = br.get(t);
        double r = v.get(0);
        for (int i = 0; i < ts.size() && ts.get(i) <= time + 1e-9; i++) r = v.get(i);
        return r;
    }

    static OpenRocketDocument doc;
    static MassComponent avionics;
    static RecoveryDevice drogue;

    static String run(Simulation base, String name, double az, double wind, double from, Integer seed,
                      double dm, double delay) throws Exception {
        if (System.getenv("CASE") != null && !Arrays.asList(System.getenv("CASE").split(",")).contains(name)) return "";
        Simulation s = base.copy();
        SimulationOptions o = s.getOptions();
        o.setLaunchIntoWind(false);
        o.setLaunchRodDirection(az);
        o.setWindSpeedAverage(wind);
        o.setWindSpeedDeviation(wind * 0.1);
        o.setWindTurbulenceIntensity(0.1);
        o.setWindDirection(from);
        if (seed != null) o.setRandomSeed(seed);
        avionics.setComponentMass(1.5 + dm);
        drogue.getDeploymentConfigurations().get(base.getFlightConfigurationId()).setDeployDelay(delay);
        s.simulate();
        FlightData d = s.getSimulatedData();
        FlightDataBranch br = d.getBranch(0);
        double rod = -1, dep = -1;
        for (FlightEvent ev : br.getEvents()) {
            if (ev.getType() == FlightEvent.Type.LAUNCHROD && rod < 0) rod = ev.getTime();
            if (ev.getType() == FlightEvent.Type.RECOVERY_DEVICE_DEPLOYMENT && ev.getSource().getID().equals(drogue.getID())) dep = ev.getTime();
        }
        double va = at(br, FlightDataType.TYPE_MACH_NUMBER, dep) * at(br, FlightDataType.TYPE_SPEED_OF_SOUND, dep);
        double rho = at(br, FlightDataType.TYPE_AIR_PRESSURE, dep) / (287.05 * at(br, FlightDataType.TYPE_AIR_TEMPERATURE, dep));
        double load = 1.7 * 0.5 * rho * va * va * 0.72 * (Math.PI * 1.10 * 1.10 / 4) / 1000.0; // kN，Cx 1.7、X1=1（SPEC 11-23）
        double R = 6371000.0, lat0 = o.getLaunchLatitude(), lon0 = o.getLaunchLongitude();
        double north = Math.toRadians(br.getLast(FlightDataType.TYPE_LATITUDE)) * R - Math.toRadians(lat0) * R;
        double east = Math.toRadians(br.getLast(FlightDataType.TYPE_LONGITUDE)) * R - Math.toRadians(lon0) * R;
        east *= Math.cos(Math.toRadians(lat0));
        double latDeg = br.getLast(FlightDataType.TYPE_LATITUDE), lonDeg = br.getLast(FlightDataType.TYPE_LONGITUDE);
        if (Math.abs(latDeg) < 2 * Math.PI) { // 版本回傳弧度時
            north = (latDeg - Math.toRadians(lat0)) * R;
            east = (lonDeg - Math.toRadians(lon0)) * R * Math.cos(Math.toRadians(lat0));
        } else {
            north = Math.toRadians(latDeg - lat0) * R;
            east = Math.toRadians(lonDeg - lon0) * R * Math.cos(Math.toRadians(lat0));
        }
        double mass = br.get(FlightDataType.TYPE_MASS).get(0);
        return String.format(Locale.ROOT, "%s,%.0f,%.2f,%.1f,%.3f,%.1f,%.3f,%.3f,%.1f,%.2f,%.1f,%.2f,%.1f,%.2f,%.1f,%.1f,%b,%.1f,%.2f",
            name, Math.toDegrees(az), wind, Math.toDegrees(from), mass, d.getMaxAltitude(),
            at(br, FlightDataType.TYPE_STABILITY, rod), br.getMaximum(FlightDataType.TYPE_STABILITY),
            d.getMaxVelocity(), d.getLaunchRodVelocity(), dep > 0 ? at(br, FlightDataType.TYPE_ALTITUDE, dep) : -1,
            delay, va, load, east, north, inside(east, north), br.getLast(FlightDataType.TYPE_TIME), d.getGroundHitVelocity());
    }

    static final String HEAD = "case,az_deg,wind_mps,wind_from_deg,mass_kg,apogee_m,rail_stab_cal,max_stab_cal,max_v_mps,rail_v_mps,"
        + "drogue_alt_m,drogue_delay_s,drogue_airspeed_mps,drogue_load_kN,east_m,north_m,in_zone,flight_s,ground_v_mps";

    public static void main(String[] a) throws Exception {
        OpenRocketCore.initialize();
        doc = new GeneralRocketLoader(new File(a[0])).load();
        for (RocketComponent c : doc.getRocket()) {
            if (c instanceof MassComponent && c.getName().startsWith("航電")) avionics = (MassComponent) c;
            if (c instanceof RecoveryDevice && c.getName().startsWith("阻力傘")) drogue = (RecoveryDevice) c;
        }
        ((Parachute) drogue).setDiameter(1.10); // 只改記憶體
        Simulation base = doc.getSimulation(0);
        if (a[1].equals("cases")) {
            PrintWriter w = new PrintWriter(new OutputStreamWriter(new FileOutputStream(a[2]), "UTF-8"));
            w.println(HEAD);
            double E = AZ_EAST, W = Math.toRadians(270), B = 0.96, dm = 0.03 * 27.407;
            w.println(run(base, "check_north_nowind", 0, 0, 0, null, 0, B));
            w.println(run(base, "east_nowind", E, 0, E, null, 0, B));
            for (int v = 1; v <= 4; v++) w.println(run(base, "east_head" + v, E, v, E, doc.getSimulation(v).getOptions().getRandomSeed(), 0, B));
            for (int v = 1; v <= 4; v++) w.println(run(base, "east_tail" + v, E, v, W, doc.getSimulation(6 + v).getOptions().getRandomSeed(), 0, B));
            for (double sign : new double[] {-1, 1}) {
                String t = sign < 0 ? "massm3" : "massp3";
                w.println(run(base, t + "_nowind", E, 0, E, null, sign * dm, B));
                w.println(run(base, t + "_head4", E, 4, E, doc.getSimulation(4).getOptions().getRandomSeed(), sign * dm, B));
                w.println(run(base, t + "_tail4", E, 4, W, doc.getSimulation(10).getOptions().getRandomSeed(), sign * dm, B));
            }
            int[] sims = {4, 14, 15, 10, 16, 17};
            for (double delay : new double[] {0.96, 2.0, 2.6}) {
                for (int k : sims) {
                    boolean tail = (k == 10 || k == 16 || k == 17);
                    w.println(run(base, "delay" + delay + (tail ? "_tail" : "_head") + "_sim" + k, E, 4, tail ? W : E,
                        doc.getSimulation(k).getOptions().getRandomSeed(), 0, delay));
                }
                w.println(run(base, "delay" + delay + "_nowind", E, 0, E, null, 0, delay));
            }
            w.close();
        } else if (a[1].equals("extra")) {
        PrintWriter w = new PrintWriter(new OutputStreamWriter(new FileOutputStream(a[2]), "UTF-8"));
        w.println(HEAD);
        double E = AZ_EAST, W = Math.toRadians(270), B = 0.96, lim = 28.5 - 27.407;
        Simulation cd = doc.getSimulation(13);
        int h = doc.getSimulation(4).getOptions().getRandomSeed(), t = doc.getSimulation(10).getOptions().getRandomSeed();
        w.println(run(cd, "cd110_nowind", E, 0, E, null, 0, B));
        w.println(run(cd, "cd110_head4", E, 4, E, h, 0, B));
        w.println(run(cd, "cd110_tail4", E, 4, W, t, 0, B));
        w.println(run(base, "mass285_nowind", E, 0, E, null, lim, B));
        w.println(run(base, "mass285_head4", E, 4, E, h, lim, B));
        w.println(run(cd, "cd110_mass285_head4", E, 4, E, h, lim, B));
        w.println(run(cd, "cd110_mass285_nowind", E, 0, E, null, lim, B));
        Simulation c9=doc.getSimulation(12); w.println(run(c9,"cd090_nowind",E,0,E,null,0,B)); w.println(run(c9,"cd090_massm3_nowind",E,0,E,null,-.03*27.407,B));
        RocketComponent ns=null; for(RocketComponent c:doc.getRocket()) if(c instanceof NoseCone) ns=c;
        w.println(run(base,"head6",E,6,E,h,0,B)); double rk=base.getOptions().getLaunchRodAngle(); base.getOptions().setLaunchRodAngle(Math.toRadians(5)); w.println(run(base,"rod85_nowind",E,0,E,null,0,B)); base.getOptions().setLaunchRodAngle(rk);
        ns.setOverrideMass(.381); w.println(run(base,"nose381_nowind",E,0,E,null,0,B)); w.println(run(c9,"nose381_cd090_nowind",E,0,E,null,0,B)); for(double m:new double[]{-.7,-.5,-.3}) w.println(run(base,"nose381_av"+(1.5+m),E,0,E,null,m,B)); ns.setOverrideMass(.508); for(double m:new double[]{-.7,-.5,-.3}) w.println(run(base,"nose508_av"+(1.5+m),E,0,E,null,m,B));
        w.close();
        } else {
            int from = Integer.parseInt(a[2]), to = Integer.parseInt(a[3]);
            PrintWriter w = new PrintWriter(new OutputStreamWriter(new FileOutputStream(a[4]), "UTF-8"));
            w.println(HEAD);
            Random rnd = new Random(20261216L);
            for (int i = 0; i < to; i++) {
                double v = rnd.nextDouble() * 4.0, dir = rnd.nextDouble() * 2 * Math.PI;
                int seed = rnd.nextInt();
                if (i < from) continue;
                w.println(run(base, "mc" + i, AZ_EAST, v, dir, seed, 0, 0.96));
                if (i % 25 == 0) w.flush();
            }
            w.close();
        }
        System.exit(0);
    }
}
