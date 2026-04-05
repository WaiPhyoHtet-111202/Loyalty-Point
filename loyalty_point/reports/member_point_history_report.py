from odoo import models, _
from odoo.exceptions import ValidationError


class PartnerXlsx(models.AbstractModel):
    _name = 'report.loyalty_point.excel_report'
    _inherit = 'report.report_xlsx.abstract'

    def generate_xlsx_report(self, workbook, data, members):
        row = 1
        header_format = workbook.add_format({
            'bold': True,
            'align': 'center',
            'valign': 'vcenter',
            'bg_color': '#B7DEE8',
            'border': 1,
        })

        text_format = workbook.add_format({
            'border': 1,
            'align': 'left',
        })

        number_format = workbook.add_format({
            'border': 1,
            'align': 'right',
            'num_format': '#,##0',
        })

        date_format = workbook.add_format({
            'border': 1,
            'num_format': 'dd-mm-yyyy',
            'align': 'center',
        })

        for obj in members:
            if not obj.point_history_ids:
                raise ValidationError(_("This Customer have no Point history"))
            sheet = workbook.add_worksheet(obj.name[:31])
            active_card = obj.member_card_line_ids.filtered('is_active')
            sheet.set_column('A:A', 25)
            sheet.set_column('B:B', 20)
            sheet.set_column('C:C', 15)
            sheet.set_column('D:D', 25)
            sheet.set_column('E:E', 18)
            sheet.set_column('F:F', 15)
            sheet.set_column('G:G', 15)
            sheet.set_column('H:H', 18)
            sheet.set_column('I:I', 20)
            sheet.set_column('J:J', 20)
            sheet.set_column('K:K', 18)
            sheet.set_column('L:L', 14)
            sheet.write('A1', 'Name', header_format)
            sheet.write('B1', 'NRC', header_format)
            sheet.write('C1', 'Phone', header_format)
            sheet.write('D1', 'Email', header_format)
            sheet.write('E1', 'Membership Level', header_format)
            sheet.write('F1', 'Card ID', header_format)
            sheet.write('G1', 'Card Type', header_format)
            sheet.write('H1', 'Card Expire Date', header_format)
            sheet.write('I1', 'Merchant Name', header_format)
            sheet.write('J1', 'Branch Name', header_format)
            sheet.write('K1', 'Type', header_format)
            sheet.write('L1', 'Points', header_format)
            for line in obj.point_history_ids:
                row += 1
                sheet.write(f"A{row}", obj.name, text_format)
                sheet.write(f"B{row}", obj.nrc, text_format)
                sheet.write(f"C{row}", obj.phone, text_format)
                sheet.write(f"D{row}", obj.email, text_format)
                sheet.write(f"E{row}", obj.membership_level, text_format)
                sheet.write(f"F{row}", active_card.card_number if active_card else "", number_format)
                sheet.write(f"G{row}", active_card.card_type if active_card else "", number_format)
                sheet.write(f"H{row}", active_card.expire_date if active_card else "", date_format)
                sheet.write(f"I{row}", line.merchant_id.name, text_format)
                sheet.write(f"J{row}", line.branch_id.name, text_format)
                sheet.write(f"K{row}", line.type, text_format)
                sheet.write(f"L{row}", line.total_points, number_format)
            sheet.write(f"K{row + 1}", "Total Points", text_format)
            sheet.write(f"L{row + 1}", obj.total_points, number_format)
