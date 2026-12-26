// Step-by-step connection guides, shown in Connect.
const GUIDES = {
  youtube: { name: 'YouTube', steps: [
    'On a computer, open <a href="https://studio.youtube.com" target="_blank" rel="noopener">studio.youtube.com</a>. Set the language to English in your account menu if it is not.',
    'Open <b>Analytics</b>, then <b>Advanced mode</b> (or <b>See more</b> under any chart).',
    'Top right, choose the period. <b>Last 90 days</b> is a good start.',
    'In the metrics menu, tick <b>Views</b>, <b>Subscribers</b>, <b>Likes</b>, <b>Shares</b> and <b>Average percentage viewed</b>.',
    'Press the download arrow, choose <b>Comma-separated values (.csv)</b>, and add the zip below as it is.'],
    note: 'YouTube puts at most 500 videos in one file. For more, export shorter periods and add each one.' },
  facebook: { name: 'Facebook Page', steps: [
    'On a computer, open <a href="https://business.facebook.com" target="_blank" rel="noopener">business.facebook.com</a> and pick your Page, top left.',
    'Open <b>Insights</b>, then <b>Content</b>.',
    'Press <b>Export data</b> above the list of posts. The button on a single chart gives a different file.',
    'Choose your Page, the dates and the <b>post</b> level, then <b>Generate</b>. Wait for it, then download the CSV.',
    'Add the CSV below.'],
    note: 'This is for Pages. Meta gives no such file for personal profiles. Meta moves these buttons around, so a name may differ a little.' },
  instagram: { name: 'Instagram', steps: [
    'In the Instagram app, switch to a free professional account: <b>Settings</b>, then <b>Account type and tools</b>.',
    'Link it to a Facebook Page, so it shows up in Meta Business Suite.',
    'On a computer, open <a href="https://business.facebook.com" target="_blank" rel="noopener">business.facebook.com</a>, then <b>Insights</b>, then <b>Content</b>.',
    'Press <b>Export data</b>, choose your Instagram account and the dates, then <b>Generate</b>.',
    'Download the CSV and add it below.'],
    note: 'Stories come in a separate file. HookDNA needs the one with posts and reels.' },
  tiktok: { name: 'TikTok', steps: [
    'On a computer, open <a href="https://www.tiktok.com/tiktokstudio/analytics" target="_blank" rel="noopener">TikTok Studio analytics</a>, with the site in English.',
    'Open the <b>Content</b> tab and choose the dates.',
    'Press <b>Download data</b> and choose <b>CSV</b>.',
    'Add the file below. If you get a zip, add the zip.'],
    note: 'TikTok leaves out the year in its dates. HookDNA takes the latest date that fits, so export at least once a year.' },
};
const KEY_GUIDES = {
  youtube: { name: 'YouTube key, to find videos taking off', steps: [
    'Open <a href="https://console.cloud.google.com/projectcreate" target="_blank" rel="noopener">Google Cloud</a> and create a project. It is free and needs no card.',
    'Search for <b>YouTube Data API v3</b> and press <b>Enable</b>.',
    'Open <b>APIs &amp; Services</b>, <b>Credentials</b>, <b>Create credentials</b>, <b>API key</b>.',
    'Under <b>API restrictions</b>, limit the key to YouTube Data API v3. Then paste it here.'],
    note: 'Each daily search uses 3 of the 100 free searches a day. By using this you agree to the <a href="https://www.youtube.com/t/terms" target="_blank" rel="noopener">YouTube Terms</a>, and the <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">Google Privacy Policy</a> applies.' },
  gemini: { name: 'Google Gemini key', steps: [
    'Open <a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener">Google AI Studio</a> and sign in.',
    'Press <b>Create API key</b>, copy it and paste it here.'],
    note: 'It has a free tier, and it can watch public YouTube videos. On the free tier Google may use what you send to improve its products.' },
};
