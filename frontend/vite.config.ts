import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  build: {
    rollupOptions: {
      output: {
        // Split vendor code so the app, UI lib, and motion ship as separate chunks.
        manualChunks(id) {
          if (!id.includes('node_modules')) return undefined;
          if (id.includes('/react/') || id.includes('/react-dom/') || id.includes('/react-router')) {
            return 'vendor-react';
          }
          if (id.includes('/@heroui/') || id.includes('/@react-aria/') || id.includes('/@react-stately/')) {
            return 'vendor-ui';
          }
          if (id.includes('/framer-motion/')) return 'vendor-motion';
          return 'vendor';
        },
      },
    },
  },
});
