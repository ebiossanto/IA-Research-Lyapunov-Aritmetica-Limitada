// Lean compiler output
// Module: LyapunovCert.Verificador
// Imports: public import Init public meta import Init public import Init public import LyapunovCert.Basic
#include <lean/lean.h>
#if defined(__clang__)
#pragma clang diagnostic ignored "-Wunused-parameter"
#pragma clang diagnostic ignored "-Wunused-label"
#elif defined(__GNUC__) && !defined(__CLANG__)
#pragma GCC diagnostic ignored "-Wunused-parameter"
#pragma GCC diagnostic ignored "-Wunused-label"
#pragma GCC diagnostic ignored "-Wunused-but-set-variable"
#endif
#ifdef __cplusplus
extern "C" {
#endif
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_numEstados(lean_object*);
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_numEstados___boxed(lean_object*);
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_custoVerificacao(lean_object*);
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_custoVerificacao___boxed(lean_object*);
static const lean_string_object lp_LyapunovCert_LyapunovCert_ConteudoLogico___closed__0_value = {.m_header = {.m_rc = 0, .m_cs_sz = 0, .m_other = 0, .m_tag = 249}, .m_size = 65, .m_capacity = 65, .m_length = 64, .m_data = "inducao sobre Nat + desigualdades sobre Fin k -> Nat (Sigma^0_1)"};
static const lean_object* lp_LyapunovCert_LyapunovCert_ConteudoLogico___closed__0 = (const lean_object*)&lp_LyapunovCert_LyapunovCert_ConteudoLogico___closed__0_value;
LEAN_EXPORT const lean_object* lp_LyapunovCert_LyapunovCert_ConteudoLogico = (const lean_object*)&lp_LyapunovCert_LyapunovCert_ConteudoLogico___closed__0_value;
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_numEstados(lean_object* v_k_1_){
_start:
{
lean_inc(v_k_1_);
return v_k_1_;
}
}
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_numEstados___boxed(lean_object* v_k_2_){
_start:
{
lean_object* v_res_3_; 
v_res_3_ = lp_LyapunovCert_LyapunovCert_numEstados(v_k_2_);
lean_dec(v_k_2_);
return v_res_3_;
}
}
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_custoVerificacao(lean_object* v_k_4_){
_start:
{
lean_inc(v_k_4_);
return v_k_4_;
}
}
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_custoVerificacao___boxed(lean_object* v_k_5_){
_start:
{
lean_object* v_res_6_; 
v_res_6_ = lp_LyapunovCert_LyapunovCert_custoVerificacao(v_k_5_);
lean_dec(v_k_5_);
return v_res_6_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_LyapunovCert_LyapunovCert_Basic(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_LyapunovCert_LyapunovCert_Verificador(uint8_t builtin) {
lean_object * res;
if (_G_initialized) return lean_io_result_mk_ok(lean_box(0));
_G_initialized = true;
lean_initialize_runtime_module();
res = initialize_Init(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Init(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_Init(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
res = initialize_LyapunovCert_LyapunovCert_Basic(builtin);
if (lean_io_result_is_error(res)) return res;
lean_dec_ref(res);
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
