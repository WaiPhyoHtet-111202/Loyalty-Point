import {Component, useState} from "@odoo/owl";

export class KPI extends Component {
    static template = "loyalty_point.kpiCard"

    static props = {
        members: {
            type: Array,
        },
        active_card: {
            type: Array
        },
        point_history: {
            type: Array
        }
    }

    setup() {
        this.state = useState({
            memberList: false,
            cardList: false
        })
    }

    showMember() {
        this.state.memberList = !this.state.memberList
    }

    showActiveCard() {
        this.state.cardList = !this.state.cardList;
    }

    get totalRewardPoints() {
        let total_reward_point = 0
        this.props.point_history.map((point) => {
            if (point.type === 'reward' || point.type === 'plus') {
                let total_point = point.point + point.adjustment_plus
                total_reward_point += total_point

            }
        })
        return total_reward_point
    }

    get totalRedeemPoints() {
        let total_redeem_point = 0
        this.props.point_history.map((point) => {
            if (point.type === 'redeem' || point.type === 'minus') {
                let total_point = point.exchange_point + point.adjustment_minus
                total_redeem_point += total_point
            }
        })
        return total_redeem_point
    }
}
