/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

import type { CreateClientConfig } from './api/generated/client.gen.ts';

export const createClientConfig: CreateClientConfig = (config) => ({
  ...config,
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8112',
  withCredentials: true, // Important: Enables cookie-based session management
});
