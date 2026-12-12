# Free Egyptian Arabic voice generation

The workflow uses **Azure AI Speech F0** with the Egyptian neural voices:
- `ar-EG-ShakirNeural` (male)
- `ar-EG-SalmaNeural` (female)

Microsoft currently lists 500,000 neural TTS characters/month in the F0 free tier. F0 also has a real-time synthesis limit of 20 transactions per 60 seconds and a 10-minute maximum audio length per request. Check the current Azure pricing and quotas before relying on the allowance.

## One-time setup (no key is stored in this repository)

1. Create an Azure account and an **Azure AI Speech** resource in the Azure portal.
2. Select the **Free F0** pricing tier. Do not select Standard/S0 or any paid add-on.
3. In the Speech resource, copy its key and region.
4. In this GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
5. Add:
   - `AZURE_SPEECH_KEY` = the Speech resource key
   - `AZURE_SPEECH_REGION` = the resource region (for example, the region code shown by Azure)
6. Never put either value in a script, commit, issue, or public file.

Then run **Actions → Render YouTube Short → Run workflow**, using a folder name under `content/shorts`.

The workflow generates `voice.mp3`, renders the vertical MP4, and stores it as a downloadable artifact for 7 days. It does **not** upload or schedule a YouTube publication.

## Cost guard

Use only the F0 resource. Do not upgrade to S0. Azure may require account verification/payment details; verify the F0 tier is selected and monitor usage in the portal. If the account asks to enable paid billing or shows a paid tier, stop rather than proceed.
