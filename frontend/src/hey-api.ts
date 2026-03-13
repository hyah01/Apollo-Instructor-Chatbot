/*
© 2026 TechEmpower. All rights reserved.
No part of this material may be copied, shared, reproduced, or distributed without written permission 
*/

/**
 * API Client Configuration
 * 
 * Configures the base settings for the OpenAPI-generated client.
 * Sets the API base URL from environment variables and enables
 * cookie-based authentication for session management.
 */

import type { CreateClientConfig } from './api/generated/client.gen.ts';
export const createClientConfig: CreateClientConfig = (config) => ({
  ...config,
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8112',
  withCredentials: true, // Required for cookie-based session management
});
