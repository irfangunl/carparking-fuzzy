"""
Bulanik Mantik Tabanli Akilli Park Asistani

Bu modul Mamdani tabanli fuzzy kontrolcuyu, uyelik fonksiyonlarini,
kural tabanini ve hesaplama yardimcilarini icerir.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl


@dataclass(frozen=True)
class RuleInfo:
    """Ekranda gosterilecek kural aciklamasi ve hesaplama bilgisi."""

    no: int
    text: str
    antecedents: Tuple[Tuple[str, str], ...]
    output_label: str


class ParkingFuzzyController:
    """Akilli park asistani icin Mamdani fuzzy kontrolcu."""

    def __init__(self) -> None:
        self.rear_universe = np.arange(0, 301, 1)
        self.side_universe = np.arange(0, 201, 1)
        self.space_universe = np.arange(3, 7.01, 0.01)
        self.command_universe = np.arange(0, 101, 1)

        self.rear_distance = ctrl.Antecedent(self.rear_universe, "Arka Mesafe")
        self.side_distance = ctrl.Antecedent(self.side_universe, "Yan Mesafe")
        self.parking_space = ctrl.Antecedent(self.space_universe, "Park Alani")
        self.maneuver = ctrl.Consequent(self.command_universe, "Manevra Komutu")

        self._build_memberships()
        self.rule_infos = self._build_rule_infos()
        self.rules = self._build_control_rules()
        self.system = ctrl.ControlSystem(self.rules)

    def _build_memberships(self) -> None:
        """Trimf ve trapmf ile tum uyelik fonksiyonlarini kurar."""

        self.rear_distance["Yakın"] = fuzz.trapmf(self.rear_universe, [0, 0, 45, 95])
        self.rear_distance["Güvenli"] = fuzz.trimf(self.rear_universe, [70, 140, 215])
        self.rear_distance["Uzak"] = fuzz.trapmf(self.rear_universe, [180, 235, 300, 300])

        self.side_distance["Çok Yakın"] = fuzz.trapmf(self.side_universe, [0, 0, 25, 55])
        self.side_distance["İdeal"] = fuzz.trimf(self.side_universe, [40, 90, 140])
        self.side_distance["Uzak"] = fuzz.trapmf(self.side_universe, [120, 155, 200, 200])

        self.parking_space["Dar"] = fuzz.trapmf(self.space_universe, [3.0, 3.0, 3.8, 4.5])
        self.parking_space["Uygun"] = fuzz.trimf(self.space_universe, [4.1, 5.0, 5.9])
        self.parking_space["Geniş"] = fuzz.trapmf(self.space_universe, [5.5, 6.1, 7.0, 7.0])

        self.maneuver["Sert Fren"] = fuzz.trapmf(self.command_universe, [0, 0, 20, 38])
        self.maneuver["Yavaş Manevra"] = fuzz.trimf(self.command_universe, [30, 50, 70])
        self.maneuver["Normal İlerleme"] = fuzz.trapmf(self.command_universe, [62, 78, 100, 100])

    def _build_rule_infos(self) -> List[RuleInfo]:
        return [
            RuleInfo(1, "IF Arka Mesafe Yakın AND Yan Mesafe Çok Yakın THEN Manevra Sert Fren", (("rear", "Yakın"), ("side", "Çok Yakın")), "Sert Fren"),
            RuleInfo(2, "IF Arka Mesafe Yakın AND Park Alanı Dar THEN Manevra Sert Fren", (("rear", "Yakın"), ("space", "Dar")), "Sert Fren"),
            RuleInfo(3, "IF Park Alanı Dar THEN Manevra Sert Fren", (("space", "Dar"),), "Sert Fren"),
            RuleInfo(4, "IF Yan Mesafe Çok Yakın AND Park Alanı Dar THEN Manevra Sert Fren", (("side", "Çok Yakın"), ("space", "Dar")), "Sert Fren"),
            RuleInfo(5, "IF Arka Mesafe Yakın AND Yan Mesafe İdeal AND Park Alanı Uygun THEN Manevra Yavaş Manevra", (("rear", "Yakın"), ("side", "İdeal"), ("space", "Uygun")), "Yavaş Manevra"),
            RuleInfo(6, "IF Arka Mesafe Güvenli AND Yan Mesafe Çok Yakın THEN Manevra Yavaş Manevra", (("rear", "Güvenli"), ("side", "Çok Yakın")), "Yavaş Manevra"),
            RuleInfo(7, "IF Arka Mesafe Güvenli AND Yan Mesafe İdeal AND Park Alanı Uygun THEN Manevra Yavaş Manevra", (("rear", "Güvenli"), ("side", "İdeal"), ("space", "Uygun")), "Yavaş Manevra"),
            RuleInfo(8, "IF Arka Mesafe Güvenli AND Park Alanı Geniş THEN Manevra Normal İlerleme", (("rear", "Güvenli"), ("space", "Geniş")), "Normal İlerleme"),
            RuleInfo(9, "IF Arka Mesafe Uzak AND Yan Mesafe İdeal AND Park Alanı Uygun THEN Manevra Normal İlerleme", (("rear", "Uzak"), ("side", "İdeal"), ("space", "Uygun")), "Normal İlerleme"),
            RuleInfo(10, "IF Arka Mesafe Uzak AND Yan Mesafe Uzak AND Park Alanı Geniş THEN Manevra Normal İlerleme", (("rear", "Uzak"), ("side", "Uzak"), ("space", "Geniş")), "Normal İlerleme"),
            RuleInfo(11, "IF Arka Mesafe Uzak AND Park Alanı Dar THEN Manevra Yavaş Manevra", (("rear", "Uzak"), ("space", "Dar")), "Yavaş Manevra"),
            RuleInfo(12, "IF Yan Mesafe Uzak AND Park Alanı Dar THEN Manevra Sert Fren", (("side", "Uzak"), ("space", "Dar")), "Sert Fren"),
            RuleInfo(13, "IF Arka Mesafe Yakın AND Yan Mesafe Uzak THEN Manevra Yavaş Manevra", (("rear", "Yakın"), ("side", "Uzak")), "Yavaş Manevra"),
            RuleInfo(14, "IF Arka Mesafe Güvenli AND Yan Mesafe Uzak AND Park Alanı Uygun THEN Manevra Yavaş Manevra", (("rear", "Güvenli"), ("side", "Uzak"), ("space", "Uygun")), "Yavaş Manevra"),
            RuleInfo(15, "IF Arka Mesafe Uzak AND Yan Mesafe Çok Yakın THEN Manevra Yavaş Manevra", (("rear", "Uzak"), ("side", "Çok Yakın")), "Yavaş Manevra"),
            RuleInfo(16, "IF Arka Mesafe Uzak AND Yan Mesafe İdeal AND Park Alanı Geniş THEN Manevra Normal İlerleme", (("rear", "Uzak"), ("side", "İdeal"), ("space", "Geniş")), "Normal İlerleme"),
            RuleInfo(17, "IF Arka Mesafe Güvenli AND Yan Mesafe İdeal AND Park Alanı Geniş THEN Manevra Normal İlerleme", (("rear", "Güvenli"), ("side", "İdeal"), ("space", "Geniş")), "Normal İlerleme"),
        ]

    def _term(self, variable_key: str, label: str):
        if variable_key == "rear":
            return self.rear_distance[label]
        if variable_key == "side":
            return self.side_distance[label]
        return self.parking_space[label]

    def _build_control_rules(self) -> List[ctrl.Rule]:
        rules = []
        for info in self.rule_infos:
            antecedent = self._term(*info.antecedents[0])
            for variable_key, label in info.antecedents[1:]:
                antecedent = antecedent & self._term(variable_key, label)
            rules.append(ctrl.Rule(antecedent, self.maneuver[info.output_label], label=f"Kural {info.no}"))
        return rules

    def calculate(self, rear_cm: float, side_cm: float, space_m: float) -> Dict[str, object]:
        """Girdileri fuzzy sistemden gecirir ve sunuma hazir sonuc dondurur."""

        active_rules = self.active_rules(rear_cm, side_cm, space_m)
        sim = ctrl.ControlSystemSimulation(self.system)
        sim.input["Arka Mesafe"] = float(rear_cm)
        sim.input["Yan Mesafe"] = float(side_cm)
        sim.input["Park Alani"] = float(space_m)
        sim.compute()

        crisp = float(sim.output.get("Manevra Komutu", self.fallback_centroid(rear_cm, side_cm, space_m, active_rules)))
        label = self.command_label(crisp)
        risk = self.risk_level(crisp, rear_cm, side_cm, space_m)

        return {
            "value": crisp,
            "label": label,
            "centroid": crisp,
            "risk": risk,
            "active_rules": active_rules,
        }

    def fallback_centroid(
        self,
        rear_cm: float,
        side_cm: float,
        space_m: float,
        active_rules: List[Dict[str, object]],
    ) -> float:
        """Scikit-fuzzy cikis uretmezse aktif kurallardan centroid sonucunu hesaplar."""

        aggregated = self.output_activation_curve(active_rules)
        if np.max(aggregated) > 0:
            return float(fuzz.defuzz(self.command_universe, aggregated, "centroid"))

        # Uc noktalarda hicbir kural yanmazsa uygulama durmasin diye emniyetli karar.
        if rear_cm < 55 or side_cm < 35 or space_m < 4.2:
            return 20.0
        if rear_cm < 120 or side_cm < 75 or space_m < 5.0:
            return 50.0
        return 82.0

    def memberships_for_inputs(self, rear_cm: float, side_cm: float, space_m: float) -> Dict[str, Dict[str, float]]:
        """Her girdi icin uyelik derecelerini hesaplar."""

        return {
            "rear": {
                label: float(fuzz.interp_membership(self.rear_universe, self.rear_distance[label].mf, rear_cm))
                for label in self.rear_distance.terms
            },
            "side": {
                label: float(fuzz.interp_membership(self.side_universe, self.side_distance[label].mf, side_cm))
                for label in self.side_distance.terms
            },
            "space": {
                label: float(fuzz.interp_membership(self.space_universe, self.parking_space[label].mf, space_m))
                for label in self.parking_space.terms
            },
        }

    def active_rules(self, rear_cm: float, side_cm: float, space_m: float) -> List[Dict[str, object]]:
        """AND icin min operatoru ile aktif kural derecelerini hesaplar."""

        degrees = self.memberships_for_inputs(rear_cm, side_cm, space_m)
        active = []
        for info in self.rule_infos:
            activation = min(degrees[var][label] for var, label in info.antecedents)
            if activation > 0:
                active.append(
                    {
                        "no": info.no,
                        "text": info.text,
                        "activation": float(activation),
                        "output": info.output_label,
                    }
                )
        return sorted(active, key=lambda item: item["activation"], reverse=True)

    def command_label(self, value: float) -> str:
        """Crisp cikisi en baskin dilsel komuta cevirir."""

        memberships = {
            label: fuzz.interp_membership(self.command_universe, self.maneuver[label].mf, value)
            for label in self.maneuver.terms
        }
        return str(max(memberships, key=memberships.get))

    def risk_level(self, value: float, rear_cm: float, side_cm: float, space_m: float) -> str:
        if 55 <= rear_cm <= 75 and 72 <= side_cm <= 108 and space_m >= 4.5:
            return "Güvenli"
        if value < 38 or rear_cm < 55 or side_cm < 35 or space_m < 4.2:
            return "Kritik"
        if value < 68 or rear_cm < 120 or side_cm < 75 or space_m < 5.0:
            return "Riskli"
        return "Güvenli"

    def variable_specs(self) -> List[Dict[str, object]]:
        """Grafik cizimi icin degiskenleri standart formatta dondurur."""

        return [
            {"title": "Arka Mesafe Sensörü", "unit": "cm", "universe": self.rear_universe, "variable": self.rear_distance},
            {"title": "Yan Mesafe Sensörü", "unit": "cm", "universe": self.side_universe, "variable": self.side_distance},
            {"title": "Park Alanı Uzunluğu", "unit": "m", "universe": self.space_universe, "variable": self.parking_space},
            {"title": "Manevra Komutu", "unit": "0-100", "universe": self.command_universe, "variable": self.maneuver},
        ]

    def output_activation_curve(self, active_rules: List[Dict[str, object]]) -> np.ndarray:
        """Aktif kurallara gore aggregate edilmis cikis uyelik egirisini uretir."""

        aggregated = np.zeros_like(self.command_universe, dtype=float)
        for rule in active_rules:
            clipped = np.fmin(rule["activation"], self.maneuver[rule["output"]].mf)
            aggregated = np.fmax(aggregated, clipped)
        return aggregated


def get_test_scenarios(controller: ParkingFuzzyController) -> List[Dict[str, object]]:
    """README ve arayuzde kullanilacak ornek test senaryolari."""

    raw = [
        (25, 20, 3.7, "Arac ve alan kritik; sistem sert fren uretmelidir."),
        (85, 90, 5.0, "Mesafeler kontrollu; yavas manevra beklenir."),
        (230, 165, 6.5, "Alan genis ve mesafeler rahat; normal ilerleme uygundur."),
        (145, 35, 5.4, "Yan mesafe dusuk oldugu icin dikkatli/yavas karar beklenir."),
        (60, 130, 4.3, "Arka mesafe sinirda ve alan dar; riskli karar beklenir."),
    ]
    scenarios = []
    for rear, side, space, comment in raw:
        result = controller.calculate(rear, side, space)
        scenarios.append(
            {
                "Arka Mesafe": rear,
                "Yan Mesafe": side,
                "Park Alanı": space,
                "Sonuç": result["label"],
                "Sayısal Çıkış": round(result["value"], 2),
                "Yorum": comment,
            }
        )
    return scenarios
