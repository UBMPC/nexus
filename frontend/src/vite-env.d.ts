/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly MODE: string;
  readonly VITE_NEXUS_API_BASE?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
