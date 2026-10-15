// Lean compiler output
// Module: LyapunovCert.Basic
// Imports: public import Init public meta import Init public import Init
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
uint8_t lean_nat_dec_eq(lean_object*, lean_object*);
lean_object* lean_nat_sub(lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_iterada___redArg(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_iterada___redArg___boxed(lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_iterada(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_iterada___boxed(lean_object*, lean_object*, lean_object*, lean_object*);
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_iterada___redArg(lean_object* v_f_1_, lean_object* v_x_2_, lean_object* v_x_3_){
_start:
{
lean_object* v_zero_4_; uint8_t v_isZero_5_; 
v_zero_4_ = lean_unsigned_to_nat(0u);
v_isZero_5_ = lean_nat_dec_eq(v_x_2_, v_zero_4_);
if (v_isZero_5_ == 1)
{
lean_dec_ref(v_f_1_);
lean_inc(v_x_3_);
return v_x_3_;
}
else
{
lean_object* v_one_6_; lean_object* v_n_7_; lean_object* v___x_8_; lean_object* v___x_9_; 
v_one_6_ = lean_unsigned_to_nat(1u);
v_n_7_ = lean_nat_sub(v_x_2_, v_one_6_);
lean_inc_ref(v_f_1_);
v___x_8_ = lp_LyapunovCert_LyapunovCert_iterada___redArg(v_f_1_, v_n_7_, v_x_3_);
lean_dec(v_n_7_);
v___x_9_ = lean_apply_1(v_f_1_, v___x_8_);
return v___x_9_;
}
}
}
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_iterada___redArg___boxed(lean_object* v_f_10_, lean_object* v_x_11_, lean_object* v_x_12_){
_start:
{
lean_object* v_res_13_; 
v_res_13_ = lp_LyapunovCert_LyapunovCert_iterada___redArg(v_f_10_, v_x_11_, v_x_12_);
lean_dec(v_x_12_);
lean_dec(v_x_11_);
return v_res_13_;
}
}
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_iterada(lean_object* v_k_14_, lean_object* v_f_15_, lean_object* v_x_16_, lean_object* v_x_17_){
_start:
{
lean_object* v___x_18_; 
v___x_18_ = lp_LyapunovCert_LyapunovCert_iterada___redArg(v_f_15_, v_x_16_, v_x_17_);
return v___x_18_;
}
}
LEAN_EXPORT lean_object* lp_LyapunovCert_LyapunovCert_iterada___boxed(lean_object* v_k_19_, lean_object* v_f_20_, lean_object* v_x_21_, lean_object* v_x_22_){
_start:
{
lean_object* v_res_23_; 
v_res_23_ = lp_LyapunovCert_LyapunovCert_iterada(v_k_19_, v_f_20_, v_x_21_, v_x_22_);
lean_dec(v_x_22_);
lean_dec(v_x_21_);
lean_dec(v_k_19_);
return v_res_23_;
}
}
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
lean_object* initialize_Init(uint8_t builtin);
void lean_initialize_runtime_module();
static bool _G_initialized = false;
LEAN_EXPORT lean_object* initialize_LyapunovCert_LyapunovCert_Basic(uint8_t builtin) {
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
return lean_io_result_mk_ok(lean_box(0));
}
#ifdef __cplusplus
}
#endif
