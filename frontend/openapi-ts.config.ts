/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import { defineConfig } from "@hey-api/openapi-ts";

export default defineConfig({
  input: "http://backend:8000/openapi.json",
  output: "src/api/generated",
  plugins: [
    {
      name: "@hey-api/client-axios",
      runtimeConfigPath: "./src/hey-api.ts",
    },
    {
      asClass: true,
      name: "@hey-api/sdk",
    },
  ],
});
