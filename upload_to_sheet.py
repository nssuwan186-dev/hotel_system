import os
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# Config
CREDENTIALS_FILE = 'credentials.json' # ใช้ไฟล์ที่ Root ตามที่เจอ
FILE_TO_UPLOAD = 'READY_TO_USE_ERP/ระบบบริหารโรงแรม_Template.xlsx'

def upload_and_convert():
    if not os.path.exists(CREDENTIALS_FILE):
        print(f"❌ Error: ไม่พบไฟล์กุญแจ {CREDENTIALS_FILE}")
        return

    print(f"🚀 กำลังเชื่อมต่อ Google Drive...")
    
    try:
        # 1. Authenticate
        creds = Credentials.from_service_account_file(
            CREDENTIALS_FILE, 
            scopes=['https://www.googleapis.com/auth/drive']
        )
        service = build('drive', 'v3', credentials=creds)

        # 2. Upload Metadata (สั่งแปลงเป็น Google Sheet)
        file_metadata = {
            'name': 'ระบบบริหารโรงแรม_Smart_Timeline_Online', 
            'mimeType': 'application/vnd.google-apps.spreadsheet'
        }
        
        # 3. Media
        media = MediaFileUpload(
            FILE_TO_UPLOAD, 
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            resumable=True
        )

        print(f"📤 กำลังอัปโหลดและแปลงไฟล์...")
        file = service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id, webViewLink'
        ).execute()

        print(f"\n✅ เสร็จสมบูรณ์! ระบบ Timeline พร้อมใช้งานออนไลน์")
        print(f"--------------------------------------------------")
        print(f"🔗 ลิงก์ Google Sheets:")
        print(f"{file.get('webViewLink')}")
        print(f"--------------------------------------------------")

    except Exception as e:
        print(f"❌ อัปโหลดล้มเหลว: {e}")

if __name__ == "__main__":
    upload_and_convert()