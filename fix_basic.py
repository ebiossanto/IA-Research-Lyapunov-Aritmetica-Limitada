import pathlib

p = pathlib.Path('C:/IC-Lyapunov/formal/LyapunovCert/Basic.lean')
s = p.read_text(encoding='utf-8')
i = s.index('/-- Todo sistema finito determin')
j = s.index('/-! ## D5. Certificado')
s = s[:i] + s[j:]
p.write_text(s, encoding='utf-8', newline='\n')
print('removido bloco existe_ciclo')
