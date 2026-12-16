"""
المشروع الهندسي: حاسبة التحليل الإنشائي للجوائز البسيطة (Simply Supported Beam Analyzer)
التخصص: الهندسة المدنية (الهندسة الإنشائية)
الوصف: يحسب البرنامج ردود الأفعال عند الركائز، أقصى قوة قص، أقصى عزم انحناء،
       وأقصى هبوط (ترخيم) لجائز بسيط الارتكاز معرض لحمل موزع بانتظام (UDL).
"""


def validate_beam_inputs(
    span_m: float,
    udl_kn_per_m: float,
    elastic_modulus_gpa: float,
    moment_of_inertia_cm4: float,
) -> None:
    """
    التحقق من صحة المدخلات الهندسية والتأكد من أنها موجبة وضمن الحدود الإنشائية المنطقية.
    يرفض القيم الصفرية أو السالبة أو القيم غير الواقعية.
    """
    if span_m <= 0 or span_m > 200:
        raise ValueError("خطأ: طول بحر الجائز (L) يجب أن يكون أكبر من 0 وأقل من أو يساوي 200 متر.")
    if udl_kn_per_m <= 0 or udl_kn_per_m > 10000:
        raise ValueError("خطأ: الحمل الموزع (w) يجب أن يكون أكبر من 0 وأقل من أو يساوي 10000 kN/m.")
    if elastic_modulus_gpa <= 0 or elastic_modulus_gpa > 1000:
        raise ValueError("خطأ: معامل المرونة (E) يجب أن يكون أكبر من 0 وأقل من أو يساوي 1000 GPa.")
    if moment_of_inertia_cm4 <= 0 or moment_of_inertia_cm4 > 1e9:
        raise ValueError("خطأ: عزم القصور الذاتي (I) يجب أن يكون أكبر من 0 وأقل من أو يساوي 10^9 cm^4.")


def calculate_reactions_and_shear(span_m: float, udl_kn_per_m: float) -> tuple[float, float, float]:
    """
    حساب ردود الأفعال الرأسية عند الركيزتين (RA, RB) وأقصى قوة قص (V_max) بوحدة kN.
    """
    total_load = udl_kn_per_m * span_m
    reaction_a = total_load / 2.0
    reaction_b = total_load / 2.0
    max_shear = reaction_a
    return reaction_a, reaction_b, max_shear


def calculate_max_bending_moment(span_m: float, udl_kn_per_m: float) -> float:
    """
    حساب أقصى عزم انحناء (M_max) في منتصف البحر بوحدة kN.m.
    المعادلة: M_max = (w * L^2) / 8
    """
    return (udl_kn_per_m * (span_m ** 2)) / 8.0


def calculate_max_deflection_mm(
    span_m: float,
    udl_kn_per_m: float,
    elastic_modulus_gpa: float,
    moment_of_inertia_cm4: float,
) -> float:
    """
    حساب أقصى هبوط رأسي (Deflection - delta_max) في منتصف الجائز بوحدة المليمتر (mm).
    المعادلة: delta_max = (5 * w * L^4) / (384 * E * I)
    """
    # توحيد الوحدات إلى النظام الدولي الأساسي (N و m):
    # 1 kN/m = 1000 N/m
    # 1 GPa = 10^9 N/m^2
    # 1 cm^4 = 10^-8 m^4
    w_n_per_m = udl_kn_per_m * 1e3
    e_pa = elastic_modulus_gpa * 1e9
    i_m4 = moment_of_inertia_cm4 * 1e-8

    deflection_m = (5.0 * w_n_per_m * (span_m ** 4)) / (384.0 * e_pa * i_m4)
    deflection_mm = deflection_m * 1000.0
    return deflection_mm


def analyze_simply_supported_beam(
    span_m: float,
    udl_kn_per_m: float,
    elastic_modulus_gpa: float,
    moment_of_inertia_cm4: float,
) -> dict:
    """
    الدالة الرئيسية لتنسيق التحليل الإنشائي وإرجاع كافة النتائج مقربة بدقة مع وحداتها.
    """
    validate_beam_inputs(span_m, udl_kn_per_m, elastic_modulus_gpa, moment_of_inertia_cm4)

    ra, rb, v_max = calculate_reactions_and_shear(span_m, udl_kn_per_m)
    m_max = calculate_max_bending_moment(span_m, udl_kn_per_m)
    delta_max = calculate_max_deflection_mm(
        span_m, udl_kn_per_m, elastic_modulus_gpa, moment_of_inertia_cm4
    )
    allowable_deflection = (span_m * 1000.0) / 360.0
    is_safe = delta_max <= allowable_deflection

    return {
        "Reaction_A_kN": round(ra, 3),
        "Reaction_B_kN": round(rb, 3),
        "Max_Shear_kN": round(v_max, 3),
        "Max_Moment_kNm": round(m_max, 3),
        "Max_Deflection_mm": round(delta_max, 3),
        "Allowable_Deflection_mm": round(allowable_deflection, 3),
        "Deflection_Status": "آمن (Safe)" if is_safe else "غير آمن - يتجاوز الحد المسموح (Unsafe)",
    }


def run_cli() -> None:
    """
    واجهة سطر الأوامر التفاعلية لاستقبال مدخلات المهندس وعرض نتائج التحليل الإنشائي.
    """
    print("=== حاسبة التحليل الإنشائي للجوائز البسيطة (Simply Supported Beam Analyzer) ===")
    try:
        span_m = float(input("أدخل طول بحر الجائز L (متر - m): "))
        udl_kn_per_m = float(input("أدخل قيمة الحمل الموزع بانتظام w (كيلونيوتن/متر - kN/m): "))
        elastic_modulus_gpa = float(input("أدخل معامل المرونة للمادة E (غيغاباسكال - GPa): "))
        moment_of_inertia_cm4 = float(input("أدخل عزم القصور الذاتي للمقطع I (سنتيمتر^4 - cm^4): "))

        results = analyze_simply_supported_beam(
            span_m, udl_kn_per_m, elastic_modulus_gpa, moment_of_inertia_cm4
        )

        print("\n--- نتائج التحليل الإنشائي ---")
        print(f"رد الفعل عند الركيزة A (RA): {results['Reaction_A_kN']} kN")
        print(f"رد الفعل عند الركيزة B (RB): {results['Reaction_B_kN']} kN")
        print(f"أقصى قوة قص (V_max): {results['Max_Shear_kN']} kN")
        print(f"أقصى عزم انحناء (M_max): {results['Max_Moment_kNm']} kN.m")
        print(f"أقصى هبوط رأسي (Δ_max): {results['Max_Deflection_mm']} mm")
        print(f"الهبوط المسموح به حسب الكود (L/360): {results['Allowable_Deflection_mm']} mm")
        print(f"حالة التحقق من الهبوط: {results['Deflection_Status']}")

    except ValueError as error:
        print(f"\n[تنبيه إدخال خاطئ]: {error}")


if __name__ == "__main__":
    run_cli()
