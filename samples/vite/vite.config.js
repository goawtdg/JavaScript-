import { defineConfig } from 'vite';

export default defineConfig({
  build: {
    minify: false, // 为了教学，不压缩代码
    rollupOptions: {
      output: {
        format: 'iife',
        name: 'app',
      },
    },
  },
});

