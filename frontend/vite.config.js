import { defineConfig } from "vite";
import tailwindcss from "@tailwindcss/vite";
import handlebars from 'vite-plugin-handlebars';
import { resolve } from 'path';

export default defineConfig({
    base: './',
    plugins: [
        handlebars({
            partialDirectory: resolve(__dirname, 'src/partials'),
            context: {
                title: 'Music LM',
            },
        }),
        tailwindcss()
    ],
    optimizeDeps: {
        include: [
            'alpinejs',
            'bootstrap',
        ]
    },
    build: {
        rollupOptions: {
            input: {
                main: resolve(__dirname, 'index.html'),
                table: resolve(__dirname, 'table.html'),
            }
        },
        outDir: 'dist',
        assetsDir: 'assets'
    }
});
