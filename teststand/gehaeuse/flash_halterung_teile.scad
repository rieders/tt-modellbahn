// Druckteile der Flash-Halterung unter eigenen Namen, weil pult_module.scad selbst ein Modul deckel() hat.
use <../../flash-halterung/gehaeuse/flash_halterung_wagendecoder.scad>
module fh_basis() basis();
module fh_klappe() deckel();
module fh_bodenplatte() boden();
