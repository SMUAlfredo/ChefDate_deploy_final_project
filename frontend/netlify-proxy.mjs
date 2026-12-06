import { writeFileSync } from 'node:fs';

const apiOrigin = process.env.CHEFDATE_API_ORIGIN;
if (!apiOrigin || !/^https:\/\/[a-z0-9-]+\.onrender\.com$/.test(apiOrigin)) {
  throw new Error('CHEFDATE_API_ORIGIN must be the HTTPS origin of the Render service.');
}

writeFileSync('dist/_redirects', `/api/* ${apiOrigin}/api/:splat 200\n`);
