cmake_minimum_required(VERSION 3.16)
project(nest LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()
set(CMAKE_CXX_FLAGS_RELEASE "-O2")

set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_SOURCE_DIR}/build)
foreach(cfg Release Debug RelWithDebInfo MinSizeRel)
  string(TOUPPER ${cfg} CFG)
  set(CMAKE_RUNTIME_OUTPUT_DIRECTORY_${CFG} ${CMAKE_SOURCE_DIR}/build)
endforeach()

set(TP ${CMAKE_SOURCE_DIR}/solver/third_party)

add_library(clipper2 STATIC
  ${TP}/Clipper2/src/clipper.engine.cpp
  ${TP}/Clipper2/src/clipper.offset.cpp
  ${TP}/Clipper2/src/clipper.rectclip.cpp)
target_include_directories(clipper2 SYSTEM PUBLIC ${TP}/Clipper2/include)

add_library(nlohmann_json INTERFACE)
target_include_directories(nlohmann_json SYSTEM INTERFACE ${TP}/nlohmann_json)

# Full -static / static winpthread fails with the CLion MinGW 15.2 toolchain
# (libwinpthread.a references the unresolved __intrinsic_setjmpex), so winpthread
# stays dynamic and its DLL is copied next to the binaries.
set(STATIC_RT -static-libstdc++ -static-libgcc)
get_filename_component(MINGW_BIN ${CMAKE_CXX_COMPILER} DIRECTORY)

# Geometry core, collision, validator, problem I/O (task 4), NFP-BLF phase 1 (task 5),
# strip-shrink + GLS phase 2 (task 7);
# linked by nest and nest_tests.
add_library(nestcore STATIC
  solver/src/geom/polygon.cpp
  solver/src/geom/offset.cpp
  solver/src/geom/fit.cpp
  solver/src/geom/poles.cpp
  solver/src/collide/collide.cpp
  solver/src/collide/grid.cpp
  solver/src/io/problem.cpp
  solver/src/io/layout.cpp
  solver/src/validate/validate.cpp
  solver/src/place/nfp.cpp
  solver/src/place/blf.cpp
  solver/src/place/portfolio.cpp
  solver/src/opt/state.cpp
  solver/src/opt/gls.cpp
  solver/src/opt/explore.cpp)
target_include_directories(nestcore PUBLIC solver/src)
target_compile_definitions(nestcore PUBLIC _USE_MATH_DEFINES)
target_compile_options(nestcore PRIVATE -Wall -Wextra)
target_link_libraries(nestcore PUBLIC nlohmann_json clipper2)

add_executable(nest solver/src/main.cpp solver/src/io/publication.cpp)
target_compile_options(nest PRIVATE -Wall -Wextra)
target_link_libraries(nest PRIVATE nestcore)
target_link_options(nest PRIVATE ${STATIC_RT})

add_executable(nest_tests solver/tests/test_main.cpp)
target_compile_definitions(nest_tests PRIVATE NEST_ROOT="${CMAKE_SOURCE_DIR}")
target_compile_options(nest_tests PRIVATE -Wall -Wextra)
target_link_libraries(nest_tests PRIVATE nestcore)
target_link_options(nest_tests PRIVATE ${STATIC_RT})

# Isolated S1 fixture. No fault hooks in nest or nestcore.
add_executable(test_publication EXCLUDE_FROM_ALL solver/tests/test_publication.cpp solver/src/io/publication.cpp)
target_compile_definitions(test_publication PRIVATE NEST_PUBLICATION_TEST)
target_compile_options(test_publication PRIVATE -Wall -Wextra)
target_link_libraries(test_publication PRIVATE nestcore)
target_link_options(test_publication PRIVATE ${STATIC_RT})
set_target_properties(test_publication PROPERTIES RUNTIME_OUTPUT_DIRECTORY_RELEASE "${CMAKE_BINARY_DIR}")

add_custom_command(TARGET nest POST_BUILD
  COMMAND ${CMAKE_COMMAND} -E copy_if_different ${MINGW_BIN}/libwinpthread-1.dll ${CMAKE_SOURCE_DIR}/build/)

# D1-A is component research only. Neither nest nor nestcore links the compactor.
add_library(joint_model STATIC EXCLUDE_FROM_ALL
  solver/src/opt/joint_constraints.cpp solver/src/opt/joint_compact.cpp)
target_link_libraries(joint_model PUBLIC nestcore)
target_compile_options(joint_model PRIVATE -Wall -Wextra)
add_executable(joint_compact EXCLUDE_FROM_ALL research/joint_compact.cpp)
add_executable(test_joint_compact EXCLUDE_FROM_ALL solver/tests/test_joint_compact.cpp)
foreach(t joint_compact test_joint_compact)
  target_link_libraries(${t} PRIVATE joint_model)
  target_compile_options(${t} PRIVATE -Wall -Wextra)
  target_link_options(${t} PRIVATE ${STATIC_RT})
  set_target_properties(${t} PROPERTIES RUNTIME_OUTPUT_DIRECTORY_RELEASE "${CMAKE_BINARY_DIR}")
endforeach()

# D2-P0. Only the observed executables supply their own copies of these
# translation units. The control links the original, uninstrumented nestcore.
add_library(directional_observers OBJECT EXCLUDE_FROM_ALL
  solver/src/opt/gls.cpp solver/src/opt/state.cpp)
target_compile_definitions(directional_observers PRIVATE DIRECTIONAL_OBSERVE)
target_include_directories(directional_observers PRIVATE research)
target_link_libraries(directional_observers PRIVATE nestcore)
target_compile_options(directional_observers PRIVATE -Wall -Wextra)
add_executable(directional_control EXCLUDE_FROM_ALL research/directional_profile.cpp)
add_executable(directional_profile EXCLUDE_FROM_ALL research/directional_profile.cpp)
add_executable(test_directional_profile EXCLUDE_FROM_ALL solver/tests/test_directional_profile.cpp)
foreach(t directional_profile test_directional_profile directional_control)
  if(NOT t STREQUAL "directional_control")
    target_sources(${t} PRIVATE $<TARGET_OBJECTS:directional_observers>)
    target_compile_definitions(${t} PRIVATE DIRECTIONAL_OBSERVE)
  endif()
  target_include_directories(${t} PRIVATE research)
  target_link_libraries(${t} PRIVATE nestcore)
  target_link_options(${t} PRIVATE ${STATIC_RT})
  target_compile_options(${t} PRIVATE -Wall -Wextra)
  set_target_properties(${t} PROPERTIES RUNTIME_OUTPUT_DIRECTORY_RELEASE "${CMAKE_BINARY_DIR}")
endforeach()

# D2-P1 only observes completed baseline work. Use the P0 GLS event hooks
# with an ordinary (unsampled) evaluator and a separate observation guard.
add_library(penalty_gls OBJECT EXCLUDE_FROM_ALL solver/src/opt/gls.cpp)
add_library(penalty_state OBJECT EXCLUDE_FROM_ALL solver/src/opt/state.cpp)
target_compile_definitions(penalty_gls PRIVATE DIRECTIONAL_OBSERVE)
target_compile_definitions(penalty_state PRIVATE PENALTY_SCREEN)
add_executable(penalty_screen EXCLUDE_FROM_ALL research/penalty_screen.cpp)
add_executable(test_penalty_screen EXCLUDE_FROM_ALL solver/tests/test_penalty_screen.cpp)
foreach(t penalty_gls penalty_state penalty_screen test_penalty_screen)
  target_include_directories(${t} PRIVATE research)
  target_compile_options(${t} PRIVATE -Wall -Wextra)
  target_link_libraries(${t} PRIVATE nestcore)
endforeach()
foreach(t penalty_screen test_penalty_screen)
  target_sources(${t} PRIVATE $<TARGET_OBJECTS:penalty_gls> $<TARGET_OBJECTS:penalty_state>)
  target_link_options(${t} PRIVATE ${STATIC_RT})
  set_target_properties(${t} PROPERTIES RUNTIME_OUTPUT_DIRECTORY_RELEASE "${CMAKE_BINARY_DIR}")
endforeach()

# D3-L0. The second BLF translation unit exports only the research entry points.
add_library(lookahead_blf OBJECT EXCLUDE_FROM_ALL solver/src/place/blf.cpp)
target_compile_definitions(lookahead_blf PRIVATE D3_LOOKAHEAD)
add_executable(test_lookahead EXCLUDE_FROM_ALL solver/tests/test_lookahead.cpp)
add_executable(lookahead_control EXCLUDE_FROM_ALL research/lookahead.cpp)
add_executable(lookahead_treatment EXCLUDE_FROM_ALL research/lookahead.cpp)
target_compile_definitions(lookahead_treatment PRIVATE D3_LOOKAHEAD)
target_sources(lookahead_treatment PRIVATE $<TARGET_OBJECTS:lookahead_blf>)
target_sources(test_lookahead PRIVATE $<TARGET_OBJECTS:lookahead_blf>)
foreach(t test_lookahead lookahead_control lookahead_treatment)
  target_link_options(${t} PRIVATE ${STATIC_RT})
  set_target_properties(${t} PROPERTIES RUNTIME_OUTPUT_DIRECTORY_RELEASE "${CMAKE_BINARY_DIR}")
endforeach()
foreach(t lookahead_blf test_lookahead lookahead_control lookahead_treatment)
  target_include_directories(${t} PRIVATE research)
  target_compile_options(${t} PRIVATE -Wall -Wextra)
  target_link_libraries(${t} PRIVATE nestcore)
endforeach()

# D3-M1-A. Only the synthetic fixture executable links the private sequence bridge.
add_library(motif_blf OBJECT EXCLUDE_FROM_ALL solver/src/place/blf.cpp)
target_compile_definitions(motif_blf PRIVATE D3_MOTIF)
add_executable(test_motif EXCLUDE_FROM_ALL solver/tests/test_motif.cpp research/motif.cpp
  $<TARGET_OBJECTS:motif_blf>)
foreach(t motif_blf test_motif)
  target_include_directories(${t} PRIVATE research)
  target_compile_options(${t} PRIVATE -Wall -Wextra)
  target_link_libraries(${t} PRIVATE nestcore)
endforeach()
target_link_options(test_motif PRIVATE ${STATIC_RT})
set_target_properties(test_motif PROPERTIES RUNTIME_OUTPUT_DIRECTORY_RELEASE "${CMAKE_BINARY_DIR}")

# B0 observes the same private BLF bridge. No driver or hooks in Level A.
add_executable(motif_driver EXCLUDE_FROM_ALL
  research/motif_driver.cpp research/motif.cpp solver/src/place/blf.cpp)
target_include_directories(motif_driver PRIVATE research)
target_compile_definitions(motif_driver PRIVATE D3_MOTIF D3_MOTIF_BENCH)
target_compile_options(motif_driver PRIVATE -Wall -Wextra)
target_link_libraries(motif_driver PRIVATE nestcore)
target_link_options(motif_driver PRIVATE ${STATIC_RT})
set_target_properties(motif_driver PROPERTIES RUNTIME_OUTPUT_DIRECTORY_RELEASE "${CMAKE_BINARY_DIR}")
