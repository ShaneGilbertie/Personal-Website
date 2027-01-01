import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://shanegilbertie.github.io',
  base: '/Personal-Website',
  output: 'static',
  vite: {
    build: {
      rolldownOptions: {
        output: {
          codeSplitting: {
            groups: [
              { name: 'three-core', test: /node_modules[\\/]three[\\/]build[\\/]three\.core\.js$/, priority: 2 },
              { name: 'three-renderer', test: /node_modules[\\/]three[\\/]build[\\/]three\.module\.js$/, priority: 1 },
            ],
          },
        },
      },
    },
  },
});
