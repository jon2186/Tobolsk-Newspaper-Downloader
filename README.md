# Tobolsk Newspaper Downloader

Windows 10/11 x64 GUI utility to download Deep Zoom pages and assemble them into per-issue PDFs.

## Build the Windows EXE on GitHub — no Python installation on your PC

1. On GitHub, create a new **empty** repository, for example `Tobolsk-Newspaper-Downloader`.
2. Upload the contents of this ZIP into the repository root. Make sure the `.github/workflows/build-windows.yml` file is included.
3. Commit the files to the `main` branch.
4. Open **Actions**. The workflow `Build Windows x64 EXE` starts automatically after the push. You can also run it manually using **Run workflow**.
5. Open the completed workflow run, scroll to **Artifacts**, and download `Tobolsk_Newspaper_Downloader_Windows_x64`.
6. Extract the downloaded ZIP. Run `Tobolsk_Newspaper_Downloader.exe`.

## Use

- Enter one or more item-page URLs, one per line.
- For a compatible viewer whose DZI descriptor links are present in the page HTML, the program tries to discover them automatically.
- If automatic discovery does not work, paste copied URLs into the DZI box with **Ctrl+V**, or click **Paste from clipboard**. You can also click **Load dzi_urls.txt** and select the file saved by the browser collector. The program extracts only unique `*.tiff.dzi` URLs and ignores tile/TIFF URLs. The 1894 issue URLs can be filled using **Insert 1894 example**.
- Choose an output folder and start the download.
- Each issue is saved in its own folder as page JPGs, cached tiles, and a PDF.

## Compatibility and limitations

Automatic discovery is best-effort. Some library pages build the viewer dynamically and do not expose DZI links in their HTML. In that case, obtain the `*.dzi` request URLs from the browser developer tools Network tab and paste them into the DZI field. The downloader supports Deep Zoom descriptors with standard tile layout (`_files/<level>/<column>_<row>.<format>`); other viewer formats need separate handling.

The 1894 example uses the 22 descriptor URLs supplied during preparation. The program was not live-tested against all other issues or all library server responses. The server may change URL structure, deny automated requests, or require a session. Use only in accordance with the library's permission and access terms.

The EXE is built on GitHub Actions runners. Python and the listed libraries are installed on the GitHub runner, not on your Windows computer.


### Вставка ссылок в Windows

В обоих текстовых полях поддерживаются `Ctrl+V` и `Shift+Insert`.
Также можно нажать правой кнопкой мыши внутри поля и выбрать «Вставить».
Для DZI-адресов можно дополнительно использовать кнопку «Вставить из буфера обмена».
