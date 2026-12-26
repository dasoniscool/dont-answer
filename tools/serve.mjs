import { serve } from './chrome.mjs'; await serve(+process.env.PORT || 4000); console.log("Don't Answer: http://localhost:" + (process.env.PORT || 4000));
