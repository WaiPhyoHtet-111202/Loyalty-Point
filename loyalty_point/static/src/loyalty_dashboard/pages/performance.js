import {Component, useState} from "@odoo/owl"

export class Performance extends Component {
    static template = "loyalty_point.performance_template";
    static props = {
        'point_history': {
            type: Array
        }
    }

    setup() {
        this.state = useState({
            filter_six_month: false,
            filter_three_month: false,
            filter_one_month: false
        })
    }

    sixMonth() {
        this.state.filter_six_month = true;
        this.state.filter_three_month = false;
        this.state.filter_one_month = false
    }

    threeMonth() {
        this.state.filter_three_month = true;
        this.state.filter_six_month = false;
        this.state.filter_one_month = false
    }

    oneMonth() {
        this.state.filter_one_month = true;
        this.state.filter_three_month = false;
    }

    get filterPointHistory() {
        if(this.state.filter_one_month) {
            let oneMonth = new Date();
            oneMonth.setMonth(oneMonth.getMonth() - 1);
            return this.props.point_history.filter((point) =>
                new Date(point.create_date.split(" ")[0]) >= oneMonth
            )
        }
        else if(this.state.filter_three_month) {
            let threeMonth = new Date();
            threeMonth.setMonth(threeMonth.getMonth() - 3);
            return this.props.point_history.filter((point) =>
                new Date(point.create_date.split(" ")[0] >= threeMonth)
            )
        }
        else {
            return this.props.point_history
        }
    }

}