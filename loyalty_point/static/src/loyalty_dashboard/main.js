/** @odoo-module **/
import { registry } from "@web/core/registry";
import { Component , useState,onWillStart} from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import {KPI} from "@loyalty_point/loyalty_dashboard/pages/kpi"
import {Performance} from "@loyalty_point/loyalty_dashboard/pages/performance"


class Dashboard extends Component {
    static template = "loyalty_point.clientaction";
    static components = {KPI,Performance}
    setup() {
        this.state = useState({
            members : [],
            active_cards : [],
            point_history : []
        })
        this.orm = useService("orm")

        onWillStart(async () => {
            await this.totalMember()
            await this.activeCard()
            await this.pointHistory()
        })
    };

    async totalMember() {
        this.state.members = await this.orm.searchRead('loyalty.member',[],['id','name','nrc','date_of_birth','age','phone','email','total_points','membership_level'])
    };

    async activeCard() {
        this.state.active_cards = await this.orm.searchRead('member.card.line',[['is_active','=',true]],['id','card_number','is_active','card_id','card_type','member_id','start_date','expire_date']);
        console.log(this.state.active_cards)
    }

    async pointHistory() {
        this.state.point_history = await this.orm.searchRead('point.transaction',[],['id','member_id','member_card_id','merchant_id','branch_id','type','reward_setting_id','point','adjustment_plus','adjustment_minus','exchange_point','create_date','state','total_points'])
        console.log(this.state.point_history)
    }


    click() {
        console.log(this.state.members)
    };
}
registry.category("actions").add("loyalty_point.loyalty_dashboard", Dashboard);
