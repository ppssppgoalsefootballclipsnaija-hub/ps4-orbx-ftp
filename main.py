import ftplib
import hashlib
import os
import flet as ft

 def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1048576)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()



def ensure_ftp_dir(ftp, remote_path):
    parts = [p for p in remote_path.strip("/").split("/") if p]
    ftp.cwd("/")
    for part in parts:
        try:
            ftp.cwd(part)
        except Exception:
            ftp.mkd(part)
            ftp.cwd(part)

def find_dlc_folders(root_dir):




    matched = []
    for entry in sorted(os.listdir(root_dir)):
        folder = os.path.join(root_dir, entry)
        if os.path.isdir(folder) and os.path.isfile(os.path.join(folder, "dlc.rpf")):
            matched.append(folder)
    return matched

def upload_all_dlc_folders(ftp, root_dir, remote_base_dir, log_fn=None):
    folders = find_dlc_folders(root_dir)
    if not folders:
        raise FileNotFoundError(f"No folders containing dlc.rpf found in {root_dir}")

    uploaded_folders = []
    for folder in folders:
        folder_name = os.path.basename(folder)
        dest_root = f"{remote_base_dir.rstrip('/')}/{folder_name}"

        for root, _, files in os.walk(folder):
            rel = os.path.relpath(root, folder)
            remote_sub = dest_root if rel == "." else f"{dest_root}/{rel.replace(os.sep, '/')}"
            ensure_ftp_dir(ftp, remote_sub)

            for fname in files:
                src_file = os.path.join(root, fname)
                with open(src_file, "rb") as f:
                    ftp.storbinary(f"STOR {fname}", f, blocksize=1048576)

        uploaded_folders.append(dest_root)
        if log_fn:
            log_fn(f"Uploaded folder: {dest_root}")

    return uploaded_folders

    
        
            
    


def main(page: ft.Page):
    page.title = "PS4 Orbx FTP"
    page.scroll = ft.ScrollMode.AUTO

    ip_field = ft.TextField(label="PS4 IP Address", hint_text="192.168.1.45")
    port_field = ft.TextField(label="FTP Port", value="2121")
    remote_field = ft.TextField(label="Remote PS4 Folder", value="/Data/orbx/gta/rpf/dlc_addon/
    file_field = ft.TextField(
        label="Local dlc.rpf Path",
        value="/storage/emulated/0/Download/PS4_Transfer/nbz8/dlc.rpf",
    )
    log_box = ft.Text("Ready.", selectable=True)

    def set_log(msg: str):
        log_box.value = msg
        page.update()

    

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
        if not os.path.exists(local_path):
            set_log(f"File not found: {local_path}")
            return

        set_log("Hashing & uploading...")
            try:
        ftp = ftplib.FTP()
        ftp.connect(ip, port, timeout=15)
        ftp.login()

        if os.path.isdir(local_path):
            uploaded = upload_all_dlc_folders(ftp, local_path, remote_dir, log_fn=set_log)
            ftp.quit()
            set_log(f"Uploaded {len(uploaded)} DLC folder(s).")
            return

        digest = sha256_file(local_path)
        filename = os.path.basename(local_path)
        ftp.cwd(remote_dir)
        with open(local_path, "rb") as f:
            ftp.storbinary(f"STOR {filename}", f, blocksize=1048576)
        ftp.quit()
        set_log(f"UPLOADED: {filename}\nTo: {remote_dir}/\nSHA256: {digest}")
    except Exception as ex:
        set_log(f"Upload failed: {ex}")


    

    page.add(
        ft.Container(
            padding=6,

            content=ft.Row(
                [
                    ft.Column(
                        [
                            ft.Text("PS4 ORBX FTP", size=20, weight=ft.FontWeight.BOLD, color="#F8FAFC"),
                            ft.Text("GoldHEN DLC Transfer", size=12, color="#94A3B8"),
                        ],
                        spacing=2,
                    ),
                    ft.Container(
                        content=ft.Text("READY", size=11, weight=ft.FontWeight.W_600, color="#93C5FD"),
                        bgcolor="#172554",
                        padding=8,

                        border_radius=999,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
        ),
        ft.Card(
            bgcolor="#111827",
            elevation=0,
            content=ft.Container(
                padding=14,
                content=ft.Column(
                    [
                        ft.Text("PS4 Connection", size=13, weight=ft.FontWeight.W_600, color="#E2E8F0"),
                        ip_field,
                        port_field,
                        remote_field,
                    ],
                    spacing=10,
                ),
            ),
        ),
        ft.Card(
            bgcolor="#111827",
            elevation=0,
            content=ft.Container(
                padding=14,
                content=ft.Column(
                    [
                        ft.Text("DLC Package", size=13, weight=ft.FontWeight.W_600, color="#E2E8F0"),
                        file_field,
                        ft.Row(
                            [
                                ft.Button("Test FTP", on_click=test_ftp, expand=True),
                                ft.Button("Upload to PS4", on_click=upload_rpf, expand=True),
                            ],
                            spacing=10,
                        ),
                    ],
                    spacing=10,
                ),
            ),
        ),
        ft.Card(
            bgcolor="#111827",
            elevation=0,
            content=ft.Container(
                padding=14,
                content=ft.Column(
                    [
                        ft.Text("Transfer Log", size=13, weight=ft.FontWeight.W_600, color="#E2E8F0"),
                        ft.Container(
                            content=log_box,
                            bgcolor="#060911",
                            padding=12,
                            border_radius=8,
                        ),
                    ],
                    spacing=8,
                ),
            ),
        ),
    )
ft.run(main)


