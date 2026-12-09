# Capacidad: 32 palabras x 32 bits (128 bytes) - 2 Puertos RW
word_size = 32
num_words = 32

num_rw_ports = 2
num_r_ports = 0
num_w_ports = 0
words_per_row = 1

tech_name = "freepdk45"

# Opciones de compilación física (modo ligero)
nominal_corner_only = True
analytical_delay = True
check_lvsdrc = False

output_name = "sram_32x32_2rw"
output_path = "macro_32x32_2rw"
