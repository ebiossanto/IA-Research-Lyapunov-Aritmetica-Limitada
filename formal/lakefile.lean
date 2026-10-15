import Lake
open Lake DSL

package «LyapunovCert» where

@[default_target]
lean_lib Raiz where
  roots := #[`Raiz, `LyapunovCert.Basic, `LyapunovCert.Lemas,
             `LyapunovCert.Verificador]
