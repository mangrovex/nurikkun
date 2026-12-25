
import qrcode
from odoo.tools import BinaryBytes
from io import BytesIO


class GenerateQrCode():
    def generate_qr_code(url):
        qr = qrcode.QRCode(version=4,
                           error_correction=qrcode.constants.ERROR_CORRECT_L,
                           box_size=20,
                           border=4,)
        qr.add_data(url)
        qr.make(fit=True)
        img = qr.make_image()
        temp = BytesIO()
        img.save(temp, format="PNG")
        qr_img = BinaryBytes(temp.getvalue())
        return qr_img
