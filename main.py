import ftplib
import hashlib
import os
import flet as ft


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def main(page: ft.Page):
    page.title = "PS4 Orbx FTP"
    page.scroll = ft.ScrollMode.AUTO

    ip_field = ft.TextField(label="PS4 IP Address", hint_text="192.168.1.45")
    port_field = ft.TextField(label="FTP Port", value="2121")
    remote_field = ft.TextField(label="Remote PS4 Folder", value="/data/GoldHEN/")
    file_field = ft.TextField(
        label="Local dlc.rpf Path",
        value="/storage/emulated/0/Download/PS4_Transfer/nbz8/dlc.rpf",
    )
    log_box = ft.Text("Ready.", selectable=True)

    def set_log(msg: str):
        log_box.value = msg
        page.update()

    def on_picked(e: ft.FilePickerResultEvent):
        if e.files:
            file_field.value = e.files[0].path or e.files[0].name
            page.update()

    picker = ft.FilePicker(on_result=on_picked)
    page.overlay.append(picker)

    def test_ftp(_):
        ip = ip_field.value.strip()
        port = int((port_field.value or "2121").strip())
        if not ip:
            set_log("Enter PS4 IP first.")
            return
        set_log("Connecting...")
        try:
            ftp = ftplib.FTP()
            ftp.connect(ip, port, timeout=8)
            ftp.login()
            pwd = ftp.pwd()
            ftp.quit()
            set_log(f"Connected OK. Remote dir: {pwd}")
        except Exception as ex:
            set_log(f"Connection failed: {ex}")

    def upload_rpf(_):
        ip = ip_field.value.strip()
        port = int((port_field.value or "2121").strip())
        remote_dir = remote_field.value.strip().rstrip("/")
        local_path = file_field.value.strip()

        if not ip:
            set_log("Enter PS4 IP first.")
            return
        if not os.path.isfile(local_path):
            set_log(f"File not found: {local_path}")
            return

        set_log("Hashing & uploading...")
        try:
            digest = sha256_file(local_path)
            filename = os.path.basename(local_path)

            ftp = ftplib.FTP()
            ftp.connect(ip, port, timeout=15)
            ftp.login()
            ftp.cwd(remote_dir)
            with open(local_path, "rb") as f:
                ftp.storbinary(f"STOR {filename}", f, blocksize=1048576)
            ftp.quit()
            set_log(f"UPLOADED: {filename}\nTo: {remote_dir}/{filename}\nSHA256: {digest}")
        except Exception as ex:
            set_log(f"Upload failed: {ex}")

    page.add(
        ip_field,
        port_field,
        remote_field,
        ft.Row([
            ft.Button("Pick dlc.rpf", on_click=lambda _: picker.pick_files(allow_multiple=False)),
        ]),
        file_field,
        ft.Row([
                            
            ft.Button("Test FTP", on_click=test_ftp),
            ft.Button("Upload to PS4", on_click=upload_rpf),
        ]),

 
        
        ft.Divider(),
        log_box,
    )


ft.run(main)

