# lib/TSD20/CMakeLists.txt
add_library(TSD20 STATIC
    TSD20.c
)

target_include_directories(TSD20 PUBLIC
    ${CMAKE_CURRENT_LIST_DIR}
)

target_link_libraries(TSD20
    pico_stdlib 
    hardware_i2c 
)
