import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'vn.lasa.lasaai',
  appName: 'LASAAI',
  webDir: 'dist',
  server: {
    // http để Android gọi được server http trong LAN (https sẽ chặn mixed content)
    androidScheme: 'http',
  },
};

export default config;
